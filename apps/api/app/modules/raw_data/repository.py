from __future__ import annotations

import uuid

from app.modules.raw_data.models import CollectionError, CollectionJob, RawItem
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


class RawDataRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_items(
        self,
        workspace_id: uuid.UUID,
        source_id: uuid.UUID | None,
        trend_id: uuid.UUID | None,
        offset: int,
        limit: int,
    ) -> tuple[list[RawItem], int]:
        query = select(RawItem).where(RawItem.workspace_id == workspace_id)
        if source_id:
            query = query.where(RawItem.source_id == source_id)
        if trend_id:
            query = query.where(RawItem.trend_id == trend_id)
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        items = list(
            (await self.db.execute(query.order_by(RawItem.published_at.desc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return items, total

    async def get(self, workspace_id: uuid.UUID, item_id: uuid.UUID) -> RawItem | None:
        return (
            await self.db.execute(select(RawItem).where(RawItem.id == item_id, RawItem.workspace_id == workspace_id))
        ).scalar_one_or_none()

    async def jobs(self, workspace_id: uuid.UUID, offset: int, limit: int) -> tuple[list[CollectionJob], int]:
        query = select(CollectionJob).where(CollectionJob.workspace_id == workspace_id)
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        items = list(
            (await self.db.execute(query.order_by(CollectionJob.created_at.desc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return items, total

    async def job(self, workspace_id: uuid.UUID, job_id: uuid.UUID) -> CollectionJob | None:
        return (
            await self.db.execute(
                select(CollectionJob).where(CollectionJob.id == job_id, CollectionJob.workspace_id == workspace_id)
            )
        ).scalar_one_or_none()

    async def errors(self, job_id: uuid.UUID) -> list[CollectionError]:
        return list(
            (await self.db.execute(select(CollectionError).where(CollectionError.collection_job_id == job_id)))
            .scalars()
            .all()
        )
