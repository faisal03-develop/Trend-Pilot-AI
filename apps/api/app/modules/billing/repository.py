from __future__ import annotations

import uuid

from app.modules.billing.models import Invoice
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class BillingRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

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

    async def invoice(self, workspace_id: uuid.UUID, invoice_id: uuid.UUID) -> Invoice | None:
        return (
            await self.db.execute(select(Invoice).where(Invoice.id == invoice_id, Invoice.workspace_id == workspace_id))
        ).scalar_one_or_none()
