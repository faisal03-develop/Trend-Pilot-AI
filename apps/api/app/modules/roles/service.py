from __future__ import annotations

from app.modules.roles.repository import RoleRepository


class RoleService:
    def __init__(self, db) -> None:
        self.repo = RoleRepository(db)

    async def roles(self):
        return await self.repo.roles()

    async def permissions(self):
        return await self.repo.permissions()

    async def role_permissions(self, role_slug: str) -> list[str]:
        return await self.repo.role_permissions(role_slug)
