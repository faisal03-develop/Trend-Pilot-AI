from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.workers.base import run_async, with_session
from app.workers.celery_app import celery_app
from sqlalchemy import delete, or_


@celery_app.task(name="maintenance.cleanup")
def cleanup_task() -> dict:
    async def handler(session):
        from app.modules.auth.models import RefreshToken
        from app.modules.raw_data.models import RawItemVersion

        now = datetime.now(UTC)
        expired_tokens = await session.execute(
            delete(RefreshToken).where(or_(RefreshToken.expires_at < now, RefreshToken.revoked_at.is_not(None)))
        )
        cutoff = now - timedelta(days=90)
        old_versions = await session.execute(delete(RawItemVersion).where(RawItemVersion.captured_at < cutoff))
        return {
            "deleted_tokens": expired_tokens.rowcount or 0,
            "deleted_raw_item_versions": old_versions.rowcount or 0,
        }

    return run_async(lambda: with_session(handler))
