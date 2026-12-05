from __future__ import annotations

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.billing.schemas import InvoiceRead, PlanRead, SubscriptionRead, UsageRead
from app.modules.billing.service import BillingService
from app.shared.schemas.common import MessageResponse
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/billing", tags=["Billing"])


@router.get("/plans", response_model=list[PlanRead])
async def list_plans(ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW))) -> list[PlanRead]:
    return [PlanRead.model_validate(plan) for plan in await BillingService(ctx.db).plans()]


@router.get("/subscription", response_model=SubscriptionRead | None)
async def get_subscription(
    ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW)),
) -> SubscriptionRead | None:
    subscription, plan = await BillingService(ctx.db).subscription(ctx.workspace_id)
    if subscription is None:
        return None
    data = SubscriptionRead.model_validate(subscription)
    return data.model_copy(update={"plan": PlanRead.model_validate(plan) if plan else None})


@router.get("/usage", response_model=UsageRead)
async def get_usage(
    ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW)),
) -> UsageRead:
    overview = await BillingService(ctx.db).usage(ctx.workspace_id)
    return UsageRead.model_validate(overview)


@router.get("/invoices", response_model=list[InvoiceRead])
async def list_invoices(
    ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW)),
) -> list[InvoiceRead]:
    return [InvoiceRead.model_validate(item) for item in await BillingService(ctx.db).invoices(ctx.workspace_id)]


@router.post("/checkout", response_model=MessageResponse)
async def checkout_disabled(
    ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_MANAGE)),
) -> MessageResponse:
    return MessageResponse(
        message="Billing is not enabled. Configure a payment provider adapter before accepting payments."
    )
