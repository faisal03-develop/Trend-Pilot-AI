from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import Depends, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.logging import user_id_ctx
from app.core.security import decode_token
from app.modules.users.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token", auto_error=False)


async def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
    token_query: Annotated[str | None, Query(alias="access_token", include_in_schema=False)] = None,
) -> User:
    raw_token = token or token_query
    if not raw_token:
        raise UnauthorizedError("Authentication required", code="not_authenticated")
    payload = decode_token(raw_token, "access")
    try:
        user_id = uuid.UUID(str(payload["sub"]))
    except (ValueError, KeyError) as exc:
        raise UnauthorizedError("Invalid token subject", code="invalid_token") from exc
    user = await db.get(User, user_id)
    if user is None or not user.is_active or user.deactivated_at is not None:
        raise UnauthorizedError("Account is inactive or does not exist", code="account_inactive")
    user_id_ctx.set(str(user.id))
    return user


async def get_optional_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User | None:
    if not token:
        return None
    try:
        return await get_current_user(token, db, None)
    except UnauthorizedError:
        return None


async def get_current_superuser(
    user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not user.is_superuser:
        raise ForbiddenError("Superuser privileges required")
    return user


def ensure_self_or_admin(user: User, target_user_id: uuid.UUID) -> None:
    if user.id != target_user_id and not user.is_superuser:
        raise ForbiddenError("You may only access your own account")


CurrentUser = Annotated[User, Depends(get_current_user)]
OptionalUser = Annotated[User | None, Depends(get_optional_user)]
SuperUser = Annotated[User, Depends(get_current_superuser)]
DbSession = Annotated[AsyncSession, Depends(get_db)]
