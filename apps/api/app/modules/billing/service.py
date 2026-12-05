from __future__ import annotations

import uuid

from app.modules.billing.models import Invoice
from app.modules.plans.service import PlanService
from app.modules.subscriptions.service import SubscriptionService
from app.modules.usage_limits.service import UsageLimitService
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class BillingService:
    """Billing is intentionally provider-agnostic and disabled by default.

    No payment is ever reported as successful without a real provider webhook.
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def plans(self):
        return await PlanService(self.db).list_public()

    async def subscription(self, workspace_id: uuid.UUID):
        return await SubscriptionService(self.db).get_current(workspace_id)

    async def usage(self, workspace_id: uuid.UUID):
        return await UsageLimitService(self.db).usage_overview(workspace_id)

    async def invoices(self, workspace_id: uuid.UUID) -> list[Invoice]:
        return list(
            (
                await self.db.execute(
                    select(Invoice).where(Invoice.workspace_id == workspace_id).order_by(Invoice.created_at.desc())
                )
            )
            .scalars()
            .all()
        )
