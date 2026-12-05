from __future__ import annotations

import uuid

from app.modules.users.models import User
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class UserRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, user_id: uuid.UUID) -> User | None:
        return await self.db.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        return (await self.db.execute(select(User).where(User.email == email.lower().strip()))).scalar_one_or_none()

    async def search(self, term: str | None, limit: int = 50) -> list[User]:
        query = select(User).order_by(User.created_at.desc()).limit(limit)
        if term:
            query = query.where(User.email.ilike(f"%{term}%"))
        return list((await self.db.execute(query)).scalars().all())
