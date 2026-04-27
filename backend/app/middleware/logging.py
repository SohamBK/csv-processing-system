import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("request")

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()

        response = await call_next(request)

        duration = time.time() - start_time

        logger.info(
            f"{request.method} {request.url.path} "
            f"status={response.status_code} "
            f"time={duration:.4f}s"
        )

        return response