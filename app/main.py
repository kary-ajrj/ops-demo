from fastapi import FastAPI, HTTPException, Request
from app.gist_client import fetch_user_gists, UserNotFound, UpstreamError, UpstreamTimeout, RateLimited
import re
import logging

from app.logging_setup import setup_logging, log_requests

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI()
app.middleware("http")(log_requests)

@app.get("/healthz")
def health_check():
    return {"status": "UP"}

@app.get("/{user}")
def get_gists(user: str, request:Request):
    rid = request.state.request_id
    if len(user) > 39 or not re.fullmatch(r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*", user):
        raise HTTPException(status_code=400, detail="Invalid username")
    try:
        gists = fetch_user_gists(user)
    except UserNotFound:
        raise HTTPException(status_code=404, detail="user not found")
    except UpstreamTimeout as e:
        logger.warning("request_id=%s upstream_timeout error=%s", rid, e)
        raise HTTPException(status_code=504, detail="github timed out")
    except RateLimited as e:
        logger.warning("request_id=%s upstream_rate_limited retry_after=%s", rid, e.retry_after)
        headers = {}
        if e.retry_after is not None:
            headers["Retry-after"] = e.retry_after
        raise HTTPException(status_code=429, headers=headers, detail="github rate limit exceeded")
    except UpstreamError as e:
        cause = type(e.__cause__).__name__ if e.__cause__ else "-"
        logger.warning("request_id=%s upstream_error error=%s cause=%s", rid, e, cause)
        raise HTTPException(status_code=502, detail="github unavailable")
    return [
        {"id": g["id"], "description": g["description"],
         "url": g["html_url"], "files": list(g["files"])}
        for g in gists
    ]

# ghostuser_847291