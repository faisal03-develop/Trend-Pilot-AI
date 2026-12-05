from __future__ import annotations

import uuid
from datetime import datetime

from app.modules.usage_limits.models import UsageEvent
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


class UsageLimitRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def sum_events(self, workspace_id: uuid.UUID, metric: str, start: datetime, end: datetime) -> int:
        return int(
            (
                await self.db.execute(
                    select(func.coalesce(func.sum(UsageEvent.quantity), 0)).where(
                        UsageEvent.workspace_id == workspace_id,
                        UsageEvent.metric == metric,
                        UsageEvent.occurred_at >= start,
                        UsageEvent.occurred_at <= end,
                    )
                )
            ).scalar_one()
        )

    async def recent(self, workspace_id: uuid.UUID, limit: int = 100) -> list[UsageEvent]:
        return list(
            (
                await self.db.execute(
                    select(UsageEvent)
                    .where(UsageEvent.workspace_id == workspace_id)
                    .order_by(UsageEvent.occurred_at.desc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )
