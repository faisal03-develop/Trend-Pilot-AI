from __future__ import annotations

import uuid

from app.modules.plans.models import Plan
from app.modules.subscriptions.models import Subscription
from app.modules.usage_limits.service import UsageLimitService
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class SubscriptionService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_current(self, workspace_id: uuid.UUID) -> tuple[Subscription | None, Plan | None]:
        return await UsageLimitService(self.db).get_subscription(workspace_id)

    async def list_for_workspace(self, workspace_id: uuid.UUID) -> list[Subscription]:
        return list(
            (
                await self.db.execute(
                    select(Subscription)
                    .where(Subscription.workspace_id == workspace_id)
                    .order_by(Subscription.created_at.desc())
                )
            )
            .scalars()
            .all()
        )
