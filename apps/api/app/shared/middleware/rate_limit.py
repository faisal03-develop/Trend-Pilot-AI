"""Redis-backed fixed-window rate limiting with a safe in-process fallback."""

from __future__ import annotations

import asyncio
import time
from collections import defaultdict
from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import settings
from app.core.logging import get_logger, request_id_ctx

logger = get_logger(__name__)

_LOCAL_BUCKETS: dict[str, tuple[int, int]] = defaultdict(lambda: (0, 0))
_LOCAL_LOCK = asyncio.Lock()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Applies coarse per-IP limits to auth and general API traffic."""

    def __init__(self, app, redis_client=None) -> None:
        super().__init__(app)
        self.redis = redis_client

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        if not settings.rate_limit_enabled or request.method == "OPTIONS":
            return await call_next(request)
        path = request.url.path
        if path.endswith(("/health/live", "/health/ready")):
            return await call_next(request)
        if path.startswith("/api/v1/auth/login") or path.startswith("/api/v1/auth/forgot-password"):
            limit = (
                settings.rate_limit_login_per_minute
                if "login" in path
                else settings.rate_limit_password_reset_per_minute
            )
            window = 60
        elif path.startswith("/api/v1"):
            limit = settings.rate_limit_api_per_minute
            window = 60
        else:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        key = f"rl:{path}:{client_ip}"
        allowed, remaining, reset = await self._check(key, limit, window)
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "error": {
                        "code": "rate_limited",
                        "message": "Too many requests. Please retry later.",
                        "details": {"retry_after": reset},
                        "request_id": request_id_ctx.get(),
                    }
                },
                headers={"Retry-After": str(reset)},
            )
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response

    async def _check(self, key: str, limit: int, window: int) -> tuple[bool, int, int]:
        now = int(time.time())
        bucket = now // window
        redis_key = f"{key}:{bucket}"
        if self.redis is not None:
            try:
                pipe = self.redis.pipeline()
                pipe.incr(redis_key)
                pipe.expire(redis_key, window + 1)
                count, _ = await pipe.execute()
                return int(count) <= limit, max(0, limit - int(count)), window
            except Exception as exc:  # pragma: no cover - redis down
                logger.warning("rate_limit_redis_failed", exc_info=exc)
        async with _LOCAL_LOCK:
            count, stored_bucket = _LOCAL_BUCKETS[key]
            if stored_bucket != bucket:
                count = 0
            count += 1
            _LOCAL_BUCKETS[key] = (count, bucket)
            return count <= limit, max(0, limit - count), window
