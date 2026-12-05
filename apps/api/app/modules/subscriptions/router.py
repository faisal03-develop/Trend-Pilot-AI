from __future__ import annotations

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.billing.schemas import PlanRead, SubscriptionRead
from app.modules.subscriptions.service import SubscriptionService
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


@router.get("", response_model=list[SubscriptionRead])
async def list_subscriptions(
    ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW)),
) -> list[SubscriptionRead]:
    subscriptions = await SubscriptionService(ctx.db).list_for_workspace(ctx.workspace_id)
    result = []
    for item in subscriptions:
        plan = await SubscriptionService(ctx.db).get_current(ctx.workspace_id)
        result.append(
            SubscriptionRead.model_validate(item).model_copy(
                update={"plan": PlanRead.model_validate(plan[1]) if plan[1] else None}
            )
        )
    return result
