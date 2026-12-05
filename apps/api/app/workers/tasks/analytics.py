from __future__ import annotations

from app.core.logging import get_logger
from app.workers.base import run_async, with_session
from app.workers.celery_app import celery_app
from sqlalchemy import select

logger = get_logger(__name__)


@celery_app.task(name="analytics.sync_workspace")
def sync_workspace_analytics_task(workspace_id: str) -> dict:
    async def handler(session):
        import uuid

        from app.modules.analytics.service import AnalyticsService

        result = await AnalyticsService(session).sync(uuid.UUID(workspace_id))
        return result.model_dump()

    return run_async(lambda: with_session(handler))


@celery_app.task(name="analytics.sync_all")
def sync_all_analytics_task() -> dict:
    async def handler(session):
        from app.modules.analytics.service import AnalyticsService
        from app.modules.workspaces.models import Workspace

        workspaces = list(
            (await session.execute(select(Workspace).where(Workspace.is_active.is_(True)))).scalars().all()
        )
        synced = 0
        for workspace in workspaces:
            try:
                await AnalyticsService(session).sync(workspace.id)
                synced += 1
            except Exception as exc:  # noqa: BLE001
                logger.exception(
                    "workspace_task_failed",
                    extra={"event": "workspace_task_failed", "error": str(exc)},
                )
                continue
        return {"workspaces_synced": synced}

    return run_async(lambda: with_session(handler))
