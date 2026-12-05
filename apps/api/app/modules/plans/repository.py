from __future__ import annotations

from app.modules.plans.models import Plan
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class PlanRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_public(self) -> list[Plan]:
        return list(
            (
                await self.db.execute(
                    select(Plan)
                    .where(Plan.is_active.is_(True), Plan.is_public.is_(True))
                    .order_by(Plan.price_cents.asc())
                )
            )
            .scalars()
            .all()
        )

    async def get_by_slug(self, slug: str) -> Plan | None:
        return (await self.db.execute(select(Plan).where(Plan.slug == slug))).scalar_one_or_none()

    async def get(self, plan_id) -> Plan | None:
        return await self.db.get(Plan, plan_id)
