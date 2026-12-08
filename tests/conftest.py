import pytest

@pytest.fixture(autouse=True)
def default_env(monkeypatch):
    monkeypatch.setenv("GITHUB_GIST_API", "https://api.github.com")
    monkeypatch.setenv("timeout", "10")
    monkeypatch.setenv("per_page", "100")