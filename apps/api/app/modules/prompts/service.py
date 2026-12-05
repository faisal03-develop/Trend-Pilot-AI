from __future__ import annotations

import uuid

from app.modules.prompts.repository import PromptRepository
from sqlalchemy.ext.asyncio import AsyncSession


class PromptService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = PromptRepository(db)

    async def templates(self, workspace_id: uuid.UUID):
        return await self.repo.templates(workspace_id)

    async def versions(self, workspace_id: uuid.UUID):
        result = {}
        for template in await self.repo.templates(workspace_id):
            result[template.id] = await self.repo.versions(template.id)
        return result
