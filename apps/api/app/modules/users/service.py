from __future__ import annotations

from datetime import UTC, datetime

from app.core.exceptions import NotFoundError, UnauthorizedError
from app.core.security import hash_password, verify_password
from app.modules.auth.repository import AuthRepository
from app.modules.users.models import User
from app.modules.users.schemas import UserUpdate
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class UserService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, user_id) -> User:
        user = await self.db.get(User, user_id)
        if user is None:
            raise NotFoundError("User not found", code="user_not_found")
        return user

    async def update_profile(self, user: User, payload: UserUpdate) -> User:
        data = payload.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(user, field, value)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def deactivate(self, user: User, password: str, reason: str | None) -> None:
        if not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Password is incorrect", code="invalid_credentials")
        user.is_active = False
        user.deactivated_at = datetime.now(UTC)
        user.preferences = {**(user.preferences or {}), "deactivation_reason": reason}
        repo = AuthRepository(self.db)
        await repo.revoke_all_for_user(user.id)
        await self.db.commit()

    async def list_users(self, search: str | None = None, limit: int = 50) -> list[User]:
        query = select(User).order_by(User.created_at.desc()).limit(limit)
        if search:
            query = query.where(User.email.ilike(f"%{search}%") | User.full_name.ilike(f"%{search}%"))
        return list((await self.db.execute(query)).scalars().all())

    async def reset_password_admin(self, user: User, new_password: str) -> User:
        user.hashed_password = hash_password(new_password)
        await AuthRepository(self.db).revoke_all_for_user(user.id)
        await self.db.commit()
        return user
