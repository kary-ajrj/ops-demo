from fastapi.testclient import TestClient
from app import main
from app.gist_client import UserNotFound
import pytest
import httpx

client = TestClient(main.app)

def test_endpoint_shapes_response(monkeypatch):
    fake = [{"id": "1", "description": "d", "html_url": "u", "files": {"a.py": {}}}]
    monkeypatch.setattr(main, "fetch_user_gists", lambda u: fake)
    r = client.get("/octocat")
    assert r.status_code == 200
    assert r.json()[0]["files"] == ["a.py"]

def test_unknown_user_is_404(monkeypatch):
    def boom(u): raise UserNotFound(u)
    monkeypatch.setattr(main, "fetch_user_gists", boom)
    assert client.get("/nobody").status_code == 404

def test_user_with_no_gists_returns_empty_list(monkeypatch):
    monkeypatch.setattr(main, "fetch_user_gists", lambda u: [])
    r = client.get("/octocat")
    assert r.status_code == 200
    assert r.json() == []

@pytest.mark.parametrize("bad", ["-abc", "abc-", "a" * 40, "ab cd", "ab.cd"])
def test_invalid_username_is_400(monkeypatch, bad):
    def should_not_be_called(u): raise AssertionError("upstream should not be called")
    monkeypatch.setattr(main, "fetch_user_gists", should_not_be_called)
    assert client.get(f"/{bad}").status_code == 400

def github_returns(monkeypatch, handler):
    real = main.fetch_user_gists
    transport = httpx.MockTransport(handler)
    monkeypatch.setattr(main, "fetch_user_gists", lambda u: real(u, transport=transport))

def test_github_timeout_is_504(monkeypatch):
    def handler(req):
        raise httpx.ReadTimeout("slow", request=req)
    github_returns(monkeypatch, handler)
    assert client.get("/octocat").status_code == 504

def test_github_500_is_502(monkeypatch):
    github_returns(monkeypatch, lambda req: httpx.Response(500))
    assert client.get("/octocat").status_code == 502

def test_rate_limit_is_429_with_retry_after(monkeypatch):
    github_returns(monkeypatch, lambda req: httpx.Response(
        429, headers={"x-ratelimit-remaining": "0", "retry-after": "60"}))
    r = client.get("/octocat")
    assert r.status_code == 429
    assert r.headers["retry-after"] == "60"

def test_healthz_is_up_and_does_not_call_github(monkeypatch):
    def should_not_be_called(u): raise AssertionError("health check must not call Github")
    monkeypatch.setattr(main, "fetch_user_gists", should_not_be_called)
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json() == {"status":"UP"}