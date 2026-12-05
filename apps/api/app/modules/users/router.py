from __future__ import annotations

import uuid

from app.api.dependencies.auth import CurrentUser, DbSession, SuperUser
from app.modules.users.schemas import UserRead, UserUpdate
from app.modules.users.service import UserService
from app.shared.schemas.common import MessageResponse
from fastapi import APIRouter, Query

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserRead)
async def get_me(user: CurrentUser) -> UserRead:
    return UserRead.model_validate(user)


@router.patch("/me", response_model=UserRead)
async def update_me(payload: UserUpdate, user: CurrentUser, db: DbSession) -> UserRead:
    return UserRead.model_validate(await UserService(db).update_profile(user, payload))


@router.get("", response_model=list[UserRead])
async def list_users(
    _: SuperUser,
    db: DbSession,
    search: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[UserRead]:
    return [UserRead.model_validate(item) for item in await UserService(db).list_users(search, limit)]


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: uuid.UUID, _: SuperUser, db: DbSession) -> UserRead:
    return UserRead.model_validate(await UserService(db).get(user_id))


@router.post("/{user_id}/reset-password", response_model=MessageResponse)
async def admin_reset_password(
    user_id: uuid.UUID, _: SuperUser, db: DbSession, new_password: str = Query(min_length=10)
) -> MessageResponse:
    await UserService(db).reset_password_admin(await UserService(db).get(user_id), new_password)
    return MessageResponse(message="Password reset and sessions revoked")
