from __future__ import annotations

import uuid

from app.modules.categories.repository import CategoryRepository
from app.modules.trends.schemas import TrendCategoryCreate
from app.modules.trends.service import TrendService


class CategoryService:
    def __init__(self, db) -> None:
        self.db = db
        self.repo = CategoryRepository(db)

    async def list_items(self, workspace_id: uuid.UUID):
        return await self.repo.list_items(workspace_id)

    async def create(self, workspace_id: uuid.UUID, payload: TrendCategoryCreate):
        return await TrendService(self.db).create_category(workspace_id, payload)
