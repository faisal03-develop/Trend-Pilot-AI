from __future__ import annotations

import uuid
from datetime import UTC, datetime

from app.modules.publishing.models import (
    PublishedPost,
    PublishingAttempt,
    PublishingJob,
    ScheduledPost,
)
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


class PublishingRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_job(self, workspace_id: uuid.UUID, job_id: uuid.UUID) -> PublishingJob | None:
        return (
            await self.db.execute(
                select(PublishingJob).where(PublishingJob.id == job_id, PublishingJob.workspace_id == workspace_id)
            )
        ).scalar_one_or_none()

    async def get_job_for_update(self, job_id: uuid.UUID) -> PublishingJob | None:
        return (
            await self.db.execute(select(PublishingJob).where(PublishingJob.id == job_id).with_for_update())
        ).scalar_one_or_none()

    async def job_by_key(self, workspace_id: uuid.UUID, key: str) -> PublishingJob | None:
        return (
            await self.db.execute(
                select(PublishingJob).where(
                    PublishingJob.workspace_id == workspace_id,
                    PublishingJob.idempotency_key == key,
                )
            )
        ).scalar_one_or_none()

    async def list_jobs(
        self, workspace_id: uuid.UUID, offset: int, limit: int, status: str | None = None
    ) -> tuple[list[PublishingJob], int]:
        query = select(PublishingJob).where(PublishingJob.workspace_id == workspace_id)
        if status:
            query = query.where(PublishingJob.status == status)
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        items = list(
            (await self.db.execute(query.order_by(PublishingJob.created_at.desc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return items, total

    async def get_published(self, workspace_id: uuid.UUID, published_id: uuid.UUID) -> PublishedPost | None:
        return (
            await self.db.execute(
                select(PublishedPost).where(
                    PublishedPost.id == published_id, PublishedPost.workspace_id == workspace_id
                )
            )
        ).scalar_one_or_none()

    async def published_for_content(self, content_id: uuid.UUID) -> list[PublishedPost]:
        return list(
            (await self.db.execute(select(PublishedPost).where(PublishedPost.content_post_id == content_id)))
            .scalars()
            .all()
        )

    async def list_published(self, workspace_id: uuid.UUID, limit: int = 100) -> list[PublishedPost]:
        return list(
            (
                await self.db.execute(
                    select(PublishedPost)
                    .where(PublishedPost.workspace_id == workspace_id)
                    .order_by(PublishedPost.published_at.desc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )

    async def published_for_job(self, job_id: uuid.UUID) -> PublishedPost | None:
        return (
            await self.db.execute(select(PublishedPost).where(PublishedPost.publishing_job_id == job_id))
        ).scalar_one_or_none()

    async def next_attempt_number(self, job_id: uuid.UUID) -> int:
        value = (
            await self.db.execute(
                select(func.max(PublishingAttempt.attempt_number)).where(PublishingAttempt.publishing_job_id == job_id)
            )
        ).scalar_one()
        return int(value or 0) + 1

    async def attempts(self, job_id: uuid.UUID) -> list[PublishingAttempt]:
        return list(
            (
                await self.db.execute(
                    select(PublishingAttempt)
                    .where(PublishingAttempt.publishing_job_id == job_id)
                    .order_by(PublishingAttempt.attempt_number.asc())
                )
            )
            .scalars()
            .all()
        )

    async def scheduled(
        self, workspace_id: uuid.UUID, offset: int, limit: int, status: str | None = None
    ) -> tuple[list[ScheduledPost], int]:
        query = select(ScheduledPost).where(ScheduledPost.workspace_id == workspace_id)
        if status:
            query = query.where(ScheduledPost.status == status)
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        items = list(
            (await self.db.execute(query.order_by(ScheduledPost.scheduled_for.asc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return items, total

    async def get_scheduled(self, workspace_id: uuid.UUID, scheduled_id: uuid.UUID) -> ScheduledPost | None:
        return (
            await self.db.execute(
                select(ScheduledPost).where(
                    ScheduledPost.id == scheduled_id, ScheduledPost.workspace_id == workspace_id
                )
            )
        ).scalar_one_or_none()

    async def scheduled_by_key(self, workspace_id: uuid.UUID, key: str) -> ScheduledPost | None:
        return (
            await self.db.execute(
                select(ScheduledPost).where(
                    ScheduledPost.workspace_id == workspace_id, ScheduledPost.idempotency_key == key
                )
            )
        ).scalar_one_or_none()

    async def due_scheduled(self, now: datetime | None = None, limit: int = 50) -> list[ScheduledPost]:
        now = now or datetime.now(UTC)
        return list(
            (
                await self.db.execute(
                    select(ScheduledPost)
                    .where(ScheduledPost.status == "scheduled", ScheduledPost.scheduled_for <= now)
                    .order_by(ScheduledPost.scheduled_for.asc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )

    async def calendar(self, workspace_id: uuid.UUID, start: datetime, end: datetime) -> list[ScheduledPost]:
        return list(
            (
                await self.db.execute(
                    select(ScheduledPost)
                    .where(
                        ScheduledPost.workspace_id == workspace_id,
                        ScheduledPost.scheduled_for >= start,
                        ScheduledPost.scheduled_for <= end,
                        ScheduledPost.status.in_(["scheduled", "publishing", "published", "failed"]),
                    )
                    .order_by(ScheduledPost.scheduled_for.asc())
                )
            )
            .scalars()
            .all()
        )
