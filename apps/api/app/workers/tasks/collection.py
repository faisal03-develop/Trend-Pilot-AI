from __future__ import annotations

import uuid

from app.core.logging import get_logger
from app.workers.base import run_async, with_session
from app.workers.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(name="collection.collect_source", bind=True, max_retries=2)
def collect_source_task(self, job_id: str) -> dict:
    async def handler(session):
        from app.modules.collectors.service import CollectionService

        job = await CollectionService(session).run(uuid.UUID(job_id))
        return {"job_id": str(job.id), "status": job.status, "created": job.items_created}

    try:
        return run_async(lambda: with_session(handler))
    except Exception as exc:  # noqa: BLE001
        logger.exception("collection_task_failed", extra={"event": "collection_task_failed"})
        raise self.retry(exc=exc, countdown=120) from exc


@celery_app.task(name="collection.collect_scheduled")
def collect_scheduled_task(source_type: str) -> dict:
    async def handler(session):
        from app.modules.collectors.service import CollectionService
        from app.modules.sources.models import Source
        from sqlalchemy import select

        sources = list(
            (
                await session.execute(
                    select(Source).where(
                        Source.source_type == source_type,
                        Source.is_enabled.is_(True),
                    )
                )
            )
            .scalars()
            .all()
        )
        service = CollectionService(session)
        triggered = 0
        for source in sources:
            await service.trigger(source, actor_id=None, trigger="scheduled")
            triggered += 1
        return {"source_type": source_type, "triggered": triggered}

    return run_async(lambda: with_session(handler))
