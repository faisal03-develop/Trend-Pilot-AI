from __future__ import annotations

from app.api.dependencies.auth import SuperUser
from app.core.database import get_db
from app.modules.admin.schemas import SystemSettingRead, SystemSettingUpdate
from app.modules.admin.service import AdminService
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/settings", response_model=list[SystemSettingRead])
async def list_settings(user: SuperUser, db: AsyncSession = Depends(get_db)) -> list[SystemSettingRead]:
    return [SystemSettingRead.model_validate(item) for item in await AdminService(db).list_settings()]


@router.put("/settings/{key}", response_model=SystemSettingRead)
async def update_setting(
    key: str, payload: SystemSettingUpdate, user: SuperUser, db: AsyncSession = Depends(get_db)
) -> SystemSettingRead:
    return SystemSettingRead.model_validate(await AdminService(db).update(key, payload, user.id))
