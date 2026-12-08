import httpx
from app.config import get_settings

class UserNotFound(Exception): ...
class UpstreamError(Exception): ...

class UpstreamTimeout(Exception): ...
class RateLimited(Exception):
    def __init__(self, retry_after=None):
        self.retry_after = retry_after
        super().__init__("Github API rate limit exceeded")

def fetch_user_gists(username: str, transport=None) -> list[dict]:
    settings = get_settings()
    try:
        with httpx.Client(base_url=settings.github_gist_api, transport=transport, timeout=settings.timeout) as client:
            resp = client.get(f"/users/{username}/gists", params={"per_page": settings.per_page})
    
    except httpx.TimeoutException as e:
        raise UpstreamTimeout(str(e)) from e
    except httpx.HTTPError as e:
        raise UpstreamError(str(e)) from e

    if resp.status_code == 404:
        raise UserNotFound(username)
    
    if (resp.status_code == 429
        or (resp.status_code == 403
        and resp.headers.get("x-ratelimit-remaining") == "0")):
        raise RateLimited (retry_after=resp.headers.get("retry-after"))

    if resp.status_code != 200:
        raise UpstreamError(f"github returned {resp.status_code}")
    return resp.json()