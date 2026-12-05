from __future__ import annotations

import uuid

from app.modules.plans.models import Plan
from app.modules.subscriptions.models import Subscription
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class SubscriptionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def current(self, workspace_id: uuid.UUID) -> tuple[Subscription | None, Plan | None]:
        row = (
            await self.db.execute(
                select(Subscription, Plan)
                .join(Plan, Plan.id == Subscription.plan_id)
                .where(Subscription.workspace_id == workspace_id)
                .order_by(Subscription.created_at.desc())
                .limit(1)
            )
        ).first()
        if row is None:
            return None, None
        return row[0], row[1]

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
