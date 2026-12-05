from __future__ import annotations

import uuid

from app.workers.base import run_async, with_session
from app.workers.celery_app import celery_app


@celery_app.task(name="research.generate")
def generate_research_task(workspace_id: str, user_id: str, trend_id: str, focus: str | None = None) -> dict:
    async def handler(session):
        from app.modules.research.schemas import ResearchCreate
        from app.modules.research.service import ResearchService

        report = await ResearchService(session).generate(
            uuid.UUID(workspace_id),
            uuid.UUID(user_id),
            ResearchCreate(trend_id=uuid.UUID(trend_id), focus=focus),
        )
        return {"report_id": str(report.id)}

    return run_async(lambda: with_session(handler))
