from __future__ import annotations

from app.api.dependencies.auth import CurrentUser, DbSession
from app.modules.billing.schemas import PlanRead
from app.modules.plans.service import PlanService
from fastapi import APIRouter

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.get("", response_model=list[PlanRead])
async def list_plans(_: CurrentUser, db: DbSession) -> list[PlanRead]:
    return [PlanRead.model_validate(plan) for plan in await PlanService(db).list_public()]
