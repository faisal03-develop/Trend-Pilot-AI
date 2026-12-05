from __future__ import annotations

import uuid
from datetime import UTC, datetime

from app.modules.auth.models import EmailVerificationToken, PasswordResetToken, RefreshToken
from app.modules.users.models import User
from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession


class AuthRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_user_by_email(self, email: str) -> User | None:
        return (await self.db.execute(select(User).where(User.email == email.lower()))).scalar_one_or_none()

    async def get_user(self, user_id: uuid.UUID) -> User | None:
        return await self.db.get(User, user_id)

    async def email_exists(self, email: str) -> bool:
        return (
            await self.db.execute(select(User.id).where(User.email == email.lower()))
        ).scalar_one_or_none() is not None

    async def create_user(self, user: User) -> User:
        self.db.add(user)
        await self.db.flush()
        return user

    async def add_refresh_token(self, token: RefreshToken) -> RefreshToken:
        self.db.add(token)
        await self.db.flush()
        return token

    async def get_refresh_token(self, token_hash: str) -> RefreshToken | None:
        return (
            await self.db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
        ).scalar_one_or_none()

    async def revoke_refresh_token(self, token: RefreshToken, replaced_by: str | None = None) -> None:
        token.revoked_at = datetime.now(UTC)
        token.replaced_by_hash = replaced_by
        await self.db.flush()

    async def revoke_family(self, family_id: uuid.UUID) -> int:
        result = await self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.family_id == family_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(UTC))
        )
        return result.rowcount or 0  # type: ignore[attr-defined]

    async def revoke_all_for_user(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(UTC))
        )
        return result.rowcount or 0  # type: ignore[attr-defined]

    async def add_email_token(self, token: EmailVerificationToken) -> None:
        self.db.add(token)
        await self.db.flush()

    async def get_email_token(self, token_hash: str) -> EmailVerificationToken | None:
        return (
            await self.db.execute(select(EmailVerificationToken).where(EmailVerificationToken.token_hash == token_hash))
        ).scalar_one_or_none()

    async def add_reset_token(self, token: PasswordResetToken) -> None:
        self.db.add(token)
        await self.db.flush()

    async def get_reset_token(self, token_hash: str) -> PasswordResetToken | None:
        return (
            await self.db.execute(select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash))
        ).scalar_one_or_none()

    async def purge_expired_tokens(self, now: datetime | None = None) -> int:
        now = now or datetime.now(UTC)
        result = await self.db.execute(delete(RefreshToken).where(RefreshToken.expires_at < now))
        return result.rowcount or 0  # type: ignore[attr-defined]
