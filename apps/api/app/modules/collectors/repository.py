from __future__ import annotations

import uuid

from app.modules.raw_data.models import CollectionError, CollectionJob, RawItem
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class CollectionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_job(self, workspace_id: uuid.UUID, job_id: uuid.UUID) -> CollectionJob | None:
        return (
            await self.db.execute(
                select(CollectionJob).where(CollectionJob.id == job_id, CollectionJob.workspace_id == workspace_id)
            )
        ).scalar_one_or_none()

    async def recent_jobs(self, workspace_id: uuid.UUID, limit: int = 50) -> list[CollectionJob]:
        return list(
            (
                await self.db.execute(
                    select(CollectionJob)
                    .where(CollectionJob.workspace_id == workspace_id)
                    .order_by(CollectionJob.created_at.desc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )

    async def errors_for_job(self, job_id: uuid.UUID) -> list[CollectionError]:
        return list(
            (await self.db.execute(select(CollectionError).where(CollectionError.collection_job_id == job_id)))
            .scalars()
            .all()
        )

    async def items_for_source(self, workspace_id: uuid.UUID, source_id: uuid.UUID, limit: int = 100) -> list[RawItem]:
        return list(
            (
                await self.db.execute(
                    select(RawItem)
                    .where(RawItem.workspace_id == workspace_id, RawItem.source_id == source_id)
                    .order_by(RawItem.published_at.desc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )
