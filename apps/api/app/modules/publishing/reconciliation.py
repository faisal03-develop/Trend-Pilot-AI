"""Manual reconciliation helpers for ambiguous publishing outcomes.

An ambiguous publish response means we do not know whether LinkedIn accepted the
post. Such jobs are never retried automatically; an operator must confirm the
external state through this module.
"""

from __future__ import annotations

import uuid

from app.core.exceptions import BadRequestError, NotFoundError
from app.modules.publishing.models import PublishingJob
from app.modules.publishing.repository import PublishingRepository
from sqlalchemy.ext.asyncio import AsyncSession


async def pending_jobs(db: AsyncSession, workspace_id: uuid.UUID) -> list[PublishingJob]:
    from sqlalchemy import select

    return list(
        (
            await db.execute(
                select(PublishingJob).where(
                    PublishingJob.workspace_id == workspace_id,
                    PublishingJob.status == "needs_reconciliation",
                )
            )
        )
        .scalars()
        .all()
    )


async def resolve(
    db: AsyncSession,
    workspace_id: uuid.UUID,
    job_id: uuid.UUID,
    *,
    external_post_id: str | None,
    note: str | None = None,
) -> PublishingJob:
    job = await PublishingRepository(db).get_job(workspace_id, job_id)
    if job is None:
        raise NotFoundError("Publishing job not found", code="publishing_job_not_found")
    if job.status != "needs_reconciliation":
        raise BadRequestError("Job is not awaiting reconciliation", code="job_not_reconcilable")
    if external_post_id:
        job.meta = {**(job.meta or {}), "reconciled_external_post_id": external_post_id}
        job.status = "published"
    else:
        job.status = "cancelled"
    job.last_error = note
    await db.commit()
    await db.refresh(job)
    return job
