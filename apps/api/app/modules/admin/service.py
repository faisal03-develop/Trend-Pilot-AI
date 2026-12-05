from __future__ import annotations

import uuid

from app.modules.admin.models import SystemSetting
from app.modules.admin.repository import AdminRepository
from app.modules.admin.schemas import SystemSettingUpdate
from sqlalchemy.ext.asyncio import AsyncSession


class AdminService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = AdminRepository(db)

    async def list_settings(self) -> list[SystemSetting]:
        return await self.repo.list_settings()

    async def public_settings(self) -> list[SystemSetting]:
        return await self.repo.list_settings(public_only=True)

    async def update(self, key: str, payload: SystemSettingUpdate, actor_id: uuid.UUID) -> SystemSetting:
        setting = await self.repo.get_setting(key)
        if setting is None:
            setting = SystemSetting(key=key, value=payload.value, description=payload.description)
            self.db.add(setting)
        else:
            setting.value = payload.value
            if payload.description is not None:
                setting.description = payload.description
        setting.updated_by_id = actor_id
        await self.db.commit()
        await self.db.refresh(setting)
        return setting
