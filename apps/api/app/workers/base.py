from __future__ import annotations

import asyncio
from collections.abc import Callable, Coroutine
from typing import Any, TypeVar

T = TypeVar("T")


def run_async(factory: Callable[[], Coroutine[Any, Any, T]]) -> T:
    """Run an async coroutine factory in a fresh event loop.

    Celery workers are synchronous; each task creates and disposes its own
    engine/session through the application session factory.
    """
    return asyncio.run(factory())


async def with_session(handler: Callable[[Any], Coroutine[Any, Any, Any]]) -> Any:
    from app.core.database import get_session_factory

    async with get_session_factory()() as session:
        try:
            result = await handler(session)
            await session.commit()
            return result
        except Exception:
            await session.rollback()
            raise
