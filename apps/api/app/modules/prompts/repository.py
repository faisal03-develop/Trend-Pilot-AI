from __future__ import annotations

import uuid

from app.modules.ai.models import PromptTemplate, PromptVersion
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession


class PromptRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def templates(self, workspace_id: uuid.UUID) -> list[PromptTemplate]:
        return list(
            (
                await self.db.execute(
                    select(PromptTemplate)
                    .where(
                        or_(
                            PromptTemplate.workspace_id == workspace_id,
                            PromptTemplate.workspace_id.is_(None),
                        )
                    )
                    .order_by(PromptTemplate.task_type.asc(), PromptTemplate.name.asc())
                )
            )
            .scalars()
            .all()
        )

    async def versions(self, template_id: uuid.UUID) -> list[PromptVersion]:
        return list(
            (
                await self.db.execute(
                    select(PromptVersion)
                    .where(PromptVersion.template_id == template_id)
                    .order_by(PromptVersion.version.desc())
                )
            )
            .scalars()
            .all()
        )
