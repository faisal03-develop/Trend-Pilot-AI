from __future__ import annotations

from app.modules.roles.models import Permission, Role, RolePermission
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class RoleRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def roles(self) -> list[Role]:
        return list((await self.db.execute(select(Role).order_by(Role.slug.asc()))).scalars().all())

    async def permissions(self) -> list[Permission]:
        return list((await self.db.execute(select(Permission).order_by(Permission.slug.asc()))).scalars().all())

    async def role_permissions(self, role_slug: str) -> list[str]:
        rows = await self.db.execute(
            select(Permission.slug)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .join(Role, Role.id == RolePermission.role_id)
            .where(Role.slug == role_slug)
            .order_by(Permission.slug.asc())
        )
        return [row[0] for row in rows.all()]
