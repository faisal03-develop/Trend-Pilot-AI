from __future__ import annotations

from app.core.exceptions import NotFoundError
from app.modules.raw_data.repository import RawDataRepository
from sqlalchemy.ext.asyncio import AsyncSession


class RawDataService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = RawDataRepository(db)

    async def list_items(self, workspace_id, source_id, trend_id, page, page_size):
        return await self.repo.list_items(workspace_id, source_id, trend_id, (page - 1) * page_size, page_size)

    async def get(self, workspace_id, item_id):
        item = await self.repo.get(workspace_id, item_id)
        if item is None:
            raise NotFoundError("Raw item not found", code="raw_item_not_found")
        return item

    async def jobs(self, workspace_id, page, page_size):
        return await self.repo.jobs(workspace_id, (page - 1) * page_size, page_size)

    async def job(self, workspace_id, job_id):
        job = await self.repo.job(workspace_id, job_id)
        if job is None:
            raise NotFoundError("Collection job not found", code="collection_job_not_found")
        return job
