import logging
import time
import uuid

from fastapi import Request

logger = logging.getLogger(__name__)


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


async def log_requests(request: Request, call_next):
    incoming = request.headers.get("x-request-id", "")
    request_id = incoming if 0 < len(incoming) <= 64 else uuid.uuid4().hex
    request.state.request_id = request_id

    start = time.perf_counter()
    status = 500  # stays 500 if the handler crashes
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        duration_ms = int((time.perf_counter() - start) * 1000)
        logger.info(
            "request_id=%s method=%s path=%s status=%s duration_ms=%d",
            request_id, request.method, request.url.path, status, duration_ms,
        )