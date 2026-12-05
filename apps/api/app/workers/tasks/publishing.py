from __future__ import annotations

import uuid

from app.workers.base import run_async, with_session
from app.workers.celery_app import celery_app
from sqlalchemy import select


@celery_app.task(name="publishing.publish_post")
def publish_post_task(job_id: str) -> dict:
    async def handler(session):
        from app.modules.publishing.service import PublishingService

        job = await PublishingService(session).execute(uuid.UUID(job_id))
        return {"job_id": str(job.id), "status": job.status}

    return run_async(lambda: with_session(handler))


@celery_app.task(name="publishing.run_due")
def run_due_task() -> dict:
    async def handler(session):
        from app.modules.publishing.service import PublishingService

        launched = await PublishingService(session).run_due()
        return {"launched": launched}

    return run_async(lambda: with_session(handler))


@celery_app.task(name="publishing.retry_due")
def retry_due_task() -> dict:
    async def handler(session):
        from datetime import UTC, datetime

        from app.modules.publishing.models import PublishingJob
        from app.modules.publishing.service import PublishingService

        now = datetime.now(UTC)
        jobs = list(
            (
                await session.execute(
                    select(PublishingJob)
                    .where(
                        PublishingJob.status == "queued",
                        PublishingJob.next_attempt_at.is_not(None),
                        PublishingJob.next_attempt_at <= now,
                    )
                    .limit(50)
                )
            )
            .scalars()
            .all()
        )
        service = PublishingService(session)
        processed = []
        for job in jobs:
            result = await service.execute(job.id)
            processed.append(str(result.id))
        return {"retried": processed}

    return run_async(lambda: with_session(handler))
