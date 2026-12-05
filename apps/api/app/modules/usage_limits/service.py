"""Plan limit enforcement and usage event recording."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from app.core.exceptions import UsageLimitExceededError
from app.modules.plans.models import Plan
from app.modules.social_accounts.models import SocialAccount
from app.modules.subscriptions.models import Subscription
from app.modules.usage_limits.models import UsageEvent
from app.modules.workspaces.models import WorkspaceMember
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

METRIC_TO_PLAN_KEY = {
    "ai_generations": "ai_generations_per_month",
    "publishings": "publishings_per_month",
    "source_collections": "source_collections_per_day",
    "connected_accounts": "connected_accounts",
    "workspace_members": "workspace_members",
}

COUNTED_METRICS = {"ai_generations", "publishings", "source_collections"}


class UsageLimitService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_subscription(self, workspace_id: uuid.UUID) -> tuple[Subscription | None, Plan | None]:
        row = (
            await self.db.execute(
                select(Subscription, Plan)
                .join(Plan, Plan.id == Subscription.plan_id)
                .where(
                    Subscription.workspace_id == workspace_id,
                    Subscription.status.in_(["active", "trialing", "past_due"]),
                )
                .order_by(Subscription.created_at.desc())
            )
        ).first()
        if row:
            return row[0], row[1]
        plan = (await self.db.execute(select(Plan).where(Plan.slug == "free"))).scalar_one_or_none()
        return None, plan

    @staticmethod
    def _period(metric: str, now: datetime) -> tuple[datetime, datetime]:
        if METRIC_TO_PLAN_KEY[metric].endswith("_per_day"):
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            return start, start + timedelta(days=1)
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if start.month == 12:
            end = start.replace(year=start.year + 1, month=1)
        else:
            end = start.replace(month=start.month + 1)
        return start, end

    async def used(self, workspace_id: uuid.UUID, metric: str, now: datetime | None = None) -> int:
        now = now or datetime.now(UTC)
        if metric == "connected_accounts":
            return int(
                (
                    await self.db.execute(
                        select(func.count(SocialAccount.id)).where(
                            SocialAccount.workspace_id == workspace_id,
                            SocialAccount.status == "connected",
                        )
                    )
                ).scalar_one()
            )
        if metric == "workspace_members":
            return int(
                (
                    await self.db.execute(
                        select(func.count(WorkspaceMember.id)).where(
                            WorkspaceMember.workspace_id == workspace_id,
                            WorkspaceMember.is_active.is_(True),
                        )
                    )
                ).scalar_one()
            )
        period_start, period_end = self._period(metric, now)
        return int(
            (
                await self.db.execute(
                    select(func.coalesce(func.sum(UsageEvent.quantity), 0)).where(
                        UsageEvent.workspace_id == workspace_id,
                        UsageEvent.metric == metric,
                        UsageEvent.occurred_at >= period_start,
                        UsageEvent.occurred_at < period_end,
                    )
                )
            ).scalar_one()
        )

    async def limit_for(self, workspace_id: uuid.UUID, metric: str) -> int | None:
        _, plan = await self.get_subscription(workspace_id)
        if plan is None:
            return None
        value = (plan.limits or {}).get(METRIC_TO_PLAN_KEY.get(metric, metric))
        return int(value) if value is not None else None

    async def check_and_record(
        self,
        *,
        workspace_id: uuid.UUID,
        metric: str,
        user_id: uuid.UUID | None = None,
        quantity: int = 1,
        source: str = "api",
        related_entity_type: str | None = None,
        related_entity_id: uuid.UUID | None = None,
        enforce: bool = True,
        meta: dict[str, Any] | None = None,
    ) -> UsageEvent | None:
        if metric not in METRIC_TO_PLAN_KEY:
            raise ValueError(f"Unknown usage metric: {metric}")
        limit = await self.limit_for(workspace_id, metric)
        current = await self.used(workspace_id, metric)
        if enforce and limit is not None and current + quantity > limit:
            raise UsageLimitExceededError(
                f"Plan limit reached for {metric} ({current}/{limit}). Upgrade your plan to continue.",
                details={"metric": metric, "used": current, "limit": limit},
            )
        if metric not in COUNTED_METRICS:
            return None
        event = UsageEvent(
            workspace_id=workspace_id,
            user_id=user_id,
            metric=metric,
            quantity=quantity,
            source=source,
            related_entity_type=related_entity_type,
            related_entity_id=related_entity_id,
            occurred_at=datetime.now(UTC),
            meta=meta or {},
        )
        self.db.add(event)
        await self.db.flush()
        return event

    async def usage_overview(self, workspace_id: uuid.UUID) -> dict[str, Any]:
        subscription, plan = await self.get_subscription(workspace_id)
        plan_slug = plan.slug if plan else "none"
        now = datetime.now(UTC)
        items = []
        limits = plan.limits if plan else {}
        for metric, plan_key in METRIC_TO_PLAN_KEY.items():
            used = await self.used(workspace_id, metric, now)
            limit_value = limits.get(plan_key)
            limit = int(limit_value) if limit_value is not None else None
            items.append(
                {
                    "metric": metric,
                    "used": used,
                    "limit": limit,
                    "remaining": max(limit - used, 0) if limit is not None else None,
                }
            )
        if METRIC_TO_PLAN_KEY["ai_generations"].endswith("_per_month"):
            period_start, period_end = self._period("ai_generations", now)
        else:  # pragma: no cover
            period_start, period_end = now, now
        return {
            "workspace_id": workspace_id,
            "plan_slug": plan_slug,
            "period_start": period_start,
            "period_end": period_end,
            "items": items,
            "subscription": subscription,
        }
