from __future__ import annotations

import uuid

from app.core.logging import get_logger
from app.workers.base import run_async, with_session
from app.workers.celery_app import celery_app
from sqlalchemy import select

logger = get_logger(__name__)


@celery_app.task(name="trends.analyze_workspace")
def analyze_workspace_task(workspace_id: str) -> dict:
    async def handler(session):
        from app.modules.trends.service import TrendService

        stats = await TrendService(session).consolidate(uuid.UUID(workspace_id))
        return {"workspace_id": workspace_id, **stats}

    return run_async(lambda: with_session(handler))


@celery_app.task(name="trends.analyze_workspaces")
def analyze_workspaces_task() -> dict:
    async def handler(session):
        from app.modules.trends.service import TrendService
        from app.modules.workspaces.models import Workspace

        workspaces = list(
            (await session.execute(select(Workspace).where(Workspace.is_active.is_(True)))).scalars().all()
        )
        processed = 0
        for workspace in workspaces:
            try:
                await TrendService(session).consolidate(workspace.id)
                processed += 1
            except Exception as exc:  # noqa: BLE001
                logger.exception(
                    "workspace_task_failed",
                    extra={"event": "workspace_task_failed", "error": str(exc)},
                )
                continue
        return {"workspaces_processed": processed}

    return run_async(lambda: with_session(handler))


@celery_app.task(name="trends.score_active")
def score_active_task() -> dict:
    async def handler(session):
        from datetime import UTC, datetime, timedelta

        from app.modules.trends.models import Trend
        from app.modules.trends.service import TrendService

        cutoff = datetime.now(UTC) - timedelta(days=14)
        trends = list(
            (await session.execute(select(Trend).where(Trend.is_active.is_(True), Trend.last_seen_at >= cutoff)))
            .scalars()
            .all()
        )
        service = TrendService(session)
        for trend in trends:
            await service.analyze_trend(trend, commit=False)
        await session.commit()
        return {"trends_scored": len(trends)}

    return run_async(lambda: with_session(handler))
