from __future__ import annotations

import uuid

from app.modules.content.models import ContentTemplate
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession


class ContentTemplateRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_items(self, workspace_id: uuid.UUID) -> list[ContentTemplate]:
        return list(
            (
                await self.db.execute(
                    select(ContentTemplate)
                    .where(
                        or_(
                            ContentTemplate.workspace_id == workspace_id,
                            ContentTemplate.workspace_id.is_(None),
                        )
                    )
                    .order_by(ContentTemplate.is_system.desc(), ContentTemplate.name.asc())
                )
            )
            .scalars()
            .all()
        )

    async def get(self, workspace_id: uuid.UUID, template_id: uuid.UUID) -> ContentTemplate | None:
        return (
            await self.db.execute(
                select(ContentTemplate).where(
                    ContentTemplate.id == template_id,
                    or_(
                        ContentTemplate.workspace_id == workspace_id,
                        ContentTemplate.workspace_id.is_(None),
                    ),
                )
            )
        ).scalar_one_or_none()
