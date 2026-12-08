import httpx, pytest
from app.gist_client import fetch_user_gists, UserNotFound, UpstreamError, UpstreamTimeout, RateLimited

def make(status, body=None):
    return httpx.MockTransport(lambda req: httpx.Response(status, json=body or []))

def test_returns_gists():
    assert fetch_user_gists("octocat", transport=make(200, [{"id": "1"}])) == [{"id": "1"}]

def test_404_raises_not_found():
    with pytest.raises(UserNotFound):
        fetch_user_gists("nobody", transport=make(404))

@pytest.mark.parametrize("exception", [
    httpx.ConnectTimeout, httpx.WriteTimeout, httpx.ReadTimeout, httpx.PoolTimeout
])
def test_upstream_returns_timeout(exception):
    def handler (req):
        raise exception("slow", request=req)
    with pytest.raises(UpstreamTimeout):
        fetch_user_gists("octocat", transport=httpx.MockTransport(handler))

def test_rate_limit_raises_rate_limited():
    t = httpx.MockTransport(lambda req: httpx.Response(
        403, headers={"x-ratelimit-remaining": "0", "retry-after": "60"}, json={}))
    with pytest.raises(RateLimited) as exc:
        fetch_user_gists("octocat", transport=t)
    assert exc.value.retry_after == "60"

def test_plain_403_is_generic_upstream_error():
    with pytest.raises(UpstreamError):
        fetch_user_gists("octocat", transport=make(403))