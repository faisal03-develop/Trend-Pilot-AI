from __future__ import annotations

from app.modules.admin.models import SystemSetting
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class AdminRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_settings(self, public_only: bool = False) -> list[SystemSetting]:
        query = select(SystemSetting)
        if public_only:
            query = query.where(SystemSetting.is_public.is_(True))
        return list((await self.db.execute(query.order_by(SystemSetting.key.asc()))).scalars().all())

    async def get_setting(self, key: str) -> SystemSetting | None:
        return (await self.db.execute(select(SystemSetting).where(SystemSetting.key == key))).scalar_one_or_none()
