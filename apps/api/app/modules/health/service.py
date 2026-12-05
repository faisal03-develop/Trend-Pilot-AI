from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from app.core.config import settings
from app.core.database import get_session_factory
from sqlalchemy import text

STARTED_AT = datetime.now(UTC)


async def check_database() -> tuple[bool, str]:
    try:
        async with get_session_factory()() as session:
            await session.execute(text("SELECT 1"))
        return True, "ok"
    except Exception as exc:  # noqa: BLE001
        return False, f"error: {type(exc).__name__}"


async def check_redis() -> tuple[bool, str]:
    try:
        import redis.asyncio as redis

        client = redis.from_url(settings.redis_url)
        await asyncio.wait_for(client.ping(), timeout=2)
        await client.aclose()
        return True, "ok"
    except Exception as exc:  # noqa: BLE001
        return False, f"unavailable: {type(exc).__name__}"


async def health_snapshot(*, include_redis: bool = True) -> dict:
    db_ok, db_detail = await check_database()
    checks = {"database": db_detail}
    healthy = db_ok
    if include_redis:
        redis_ok, redis_detail = await check_redis()
        checks["redis"] = redis_detail
        # Redis is required for workers; readiness fails without it in production.
        if settings.is_production and not redis_ok:
            healthy = False
    return {
        "status": "ok" if healthy else "degraded",
        "version": "0.1.0",
        "checks": checks,
    }
