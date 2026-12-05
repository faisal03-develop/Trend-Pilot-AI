from __future__ import annotations

from typing import Annotated

from app.api.dependencies.auth import CurrentUser, DbSession
from app.core.config import settings
from app.modules.auth.schemas import (
    ChangePasswordRequest,
    DeactivateAccountRequest,
    ForgotPasswordRequest,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenPair,
    VerifyEmailRequest,
)
from app.modules.auth.service import AuthService
from app.modules.users.schemas import UserRead, UserUpdate
from app.shared.schemas.common import MessageResponse
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _service(db: DbSession) -> AuthService:
    return AuthService(db)


@router.post("/register", response_model=TokenPair, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: DbSession) -> TokenPair:
    return await _service(db).register(payload)


@router.post("/login", response_model=TokenPair)
async def login(payload: LoginRequest, db: DbSession) -> TokenPair:
    return await _service(db).login(payload)


@router.post("/token", response_model=TokenPair, include_in_schema=False)
async def login_form(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DbSession,
) -> TokenPair:
    return await _service(db).login(LoginRequest(email=form.username, password=form.password))


@router.post("/refresh", response_model=TokenPair)
async def refresh(payload: RefreshRequest, db: DbSession) -> TokenPair:
    return await _service(db).refresh(payload.refresh_token)


@router.post("/logout", response_model=MessageResponse)
async def logout(payload: LogoutRequest, user: CurrentUser, db: DbSession) -> MessageResponse:
    await _service(db).logout(user, payload.refresh_token, payload.all_sessions)
    return MessageResponse(message="Logged out")


@router.post("/verify-email", response_model=UserRead)
async def verify_email(payload: VerifyEmailRequest, db: DbSession) -> UserRead:
    user = await _service(db).verify_email(payload.token)
    return UserRead.model_validate(user)


@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification(user: CurrentUser, db: DbSession) -> MessageResponse:
    await _service(db).resend_verification(user)
    return MessageResponse(message="If your email is unverified, a new verification link has been sent")


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(payload: ForgotPasswordRequest, db: DbSession) -> MessageResponse:
    await _service(db).forgot_password(payload.email)
    return MessageResponse(message="If an account exists, a password reset link has been sent")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(payload: ResetPasswordRequest, db: DbSession) -> MessageResponse:
    await _service(db).reset_password(payload.token, payload.new_password)
    return MessageResponse(message="Password has been reset. Please sign in again.")


@router.post("/change-password", response_model=MessageResponse)
async def change_password(payload: ChangePasswordRequest, user: CurrentUser, db: DbSession) -> MessageResponse:
    await _service(db).change_password(user, payload.current_password, payload.new_password)
    return MessageResponse(message="Password changed. All sessions were revoked.")


@router.get("/me", response_model=UserRead)
async def me(user: CurrentUser) -> UserRead:
    return UserRead.model_validate(user)


@router.patch("/me", response_model=UserRead)
async def update_me(payload: UserUpdate, user: CurrentUser, db: DbSession) -> UserRead:
    from app.modules.users.service import UserService

    updated = await UserService(db).update_profile(user, payload)
    return UserRead.model_validate(updated)


@router.post("/deactivate", response_model=MessageResponse)
async def deactivate(payload: DeactivateAccountRequest, user: CurrentUser, db: DbSession) -> MessageResponse:
    from app.modules.users.service import UserService

    await UserService(db).deactivate(user, payload.password, payload.reason)
    return MessageResponse(message="Account deactivated")


@router.get("/config", response_model=dict, include_in_schema=False)
async def public_auth_config() -> dict:
    return {
        "password_min_length": 10,
        "refresh_token_days": settings.jwt_refresh_token_expire_days,
        "access_token_minutes": settings.jwt_access_token_expire_minutes,
    }
