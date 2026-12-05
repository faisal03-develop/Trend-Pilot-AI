from __future__ import annotations

import uuid

from app.modules.trends.models import TrendCategory
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession


class CategoryRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_items(self, workspace_id: uuid.UUID) -> list[TrendCategory]:
        return list(
            (
                await self.db.execute(
                    select(TrendCategory)
                    .where(
                        or_(TrendCategory.workspace_id == workspace_id, TrendCategory.workspace_id.is_(None)),
                        TrendCategory.is_active.is_(True),
                    )
                    .order_by(TrendCategory.is_system.desc(), TrendCategory.name.asc())
                )
            )
            .scalars()
            .all()
        )
