from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from app.core.bootstrap import provision_workspace, seed_reference_data
from app.core.config import settings
from app.core.exceptions import BadRequestError, ConflictError, UnauthorizedError
from app.core.logging import get_logger
from app.core.security import (
    create_token,
    decode_token,
    generate_opaque_token,
    hash_password,
    hash_token,
    password_needs_rehash,
    verify_password,
)
from app.modules.auth.models import EmailVerificationToken, PasswordResetToken, RefreshToken
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import (
    AuthUser,
    AuthWorkspace,
    LoginRequest,
    RegisterRequest,
    TokenPair,
)
from app.modules.notifications.email import password_reset_email, send_email, verification_email
from app.modules.users.models import User
from app.modules.workspaces.models import Workspace, WorkspaceMember
from app.shared.utils.dates import ensure_utc
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = AuthRepository(db)

    async def register(self, payload: RegisterRequest) -> TokenPair:
        if await self.repo.email_exists(payload.email):
            raise ConflictError("An account with this email already exists", code="email_in_use")
        user = User(
            email=payload.email.lower().strip(),
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name.strip(),
            is_active=True,
            is_verified=False,
        )
        await self.repo.create_user(user)
        await seed_reference_data(self.db, commit=False)
        workspace = await provision_workspace(
            self.db,
            owner=user,
            name=(payload.workspace_name or f"{user.full_name}'s Workspace").strip(),
        )
        await self._send_verification(user)
        await self.db.commit()
        return await self._issue_token_pair(user, workspace=workspace)

    async def login(self, payload: LoginRequest) -> TokenPair:
        user = await self.repo.get_user_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password", code="invalid_credentials")
        if not user.is_active or user.deactivated_at is not None:
            raise UnauthorizedError("This account is deactivated", code="account_inactive")
        if password_needs_rehash(user.hashed_password):
            user.hashed_password = hash_password(payload.password)
        user.last_login_at = datetime.now(UTC)
        workspace = await self._select_workspace(user, payload.workspace_id)
        await self.db.commit()
        return await self._issue_token_pair(user, workspace=workspace)

    async def refresh(self, raw_refresh_token: str) -> TokenPair:
        payload = decode_token(raw_refresh_token, "refresh")
        token_hash = hash_token(raw_refresh_token)
        stored = await self.repo.get_refresh_token(token_hash)
        if stored is None:
            raise UnauthorizedError("Refresh token is not recognized", code="invalid_refresh_token")
        if stored.revoked_at is not None:
            # Reuse detection: revoke the whole rotation family.
            await self.repo.revoke_family(stored.family_id)
            await self.db.commit()
            logger.warning(
                "refresh_token_reuse_detected",
                extra={"event": "refresh_token_reuse_detected", "user_id": str(stored.user_id)},
            )
            raise UnauthorizedError("Refresh token reuse detected", code="token_reuse_detected")
        expires_at = ensure_utc(stored.expires_at)
        if expires_at is not None and expires_at <= datetime.now(UTC):
            await self.repo.revoke_refresh_token(stored)
            await self.db.commit()
            raise UnauthorizedError("Refresh token has expired", code="token_expired")
        user = await self.repo.get_user(stored.user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("Account is inactive", code="account_inactive")
        workspace_id = payload.get("workspace_id")
        workspace = await self._select_workspace(user, workspace_id)
        new_refresh = create_token(
            str(user.id),
            "refresh",
            extra_claims={"family_id": str(stored.family_id), "workspace_id": str(workspace.id) if workspace else None},
        )
        await self.repo.revoke_refresh_token(stored, replaced_by=hash_token(new_refresh))
        await self.db.commit()
        return await self._issue_token_pair(
            user,
            workspace=workspace,
            family_id=stored.family_id,
            preissued_refresh=new_refresh,
        )

    async def logout(self, user: User, raw_refresh_token: str | None, all_sessions: bool) -> None:
        if all_sessions or not raw_refresh_token:
            await self.repo.revoke_all_for_user(user.id)
        else:
            stored = await self.repo.get_refresh_token(hash_token(raw_refresh_token))
            if stored and stored.user_id == user.id:
                await self.repo.revoke_refresh_token(stored)
        await self.db.commit()

    async def verify_email(self, raw_token: str) -> User:
        stored = await self.repo.get_email_token(hash_token(raw_token))
        if stored is None or stored.used_at is not None:
            raise BadRequestError("Invalid or already used verification token", code="invalid_token")
        expires_at = ensure_utc(stored.expires_at)
        if expires_at is not None and expires_at <= datetime.now(UTC):
            raise BadRequestError("Verification token has expired", code="token_expired")
        user = await self.repo.get_user(stored.user_id)
        if user is None:
            raise BadRequestError("Invalid verification token", code="invalid_token")
        user.is_verified = True
        stored.used_at = datetime.now(UTC)
        await self.db.commit()
        return user

    async def forgot_password(self, email: str) -> None:
        user = await self.repo.get_user_by_email(email)
        if user is None or not user.is_active:
            # Uniform response prevents account enumeration.
            return
        raw_token = generate_opaque_token()
        self.db.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=hash_token(raw_token),
                expires_at=datetime.now(UTC) + timedelta(hours=1),
            )
        )
        await self.db.commit()
        payload = password_reset_email(user.full_name, raw_token)
        payload.to = user.email
        await send_email(payload.to, payload.subject, payload.text, payload.html)

    async def reset_password(self, raw_token: str, new_password: str) -> None:
        stored = await self.repo.get_reset_token(hash_token(raw_token))
        if stored is None or stored.used_at is not None:
            raise BadRequestError("Invalid or already used reset token", code="invalid_token")
        expires_at = ensure_utc(stored.expires_at)
        if expires_at is not None and expires_at <= datetime.now(UTC):
            raise BadRequestError("Reset token has expired", code="token_expired")
        user = await self.repo.get_user(stored.user_id)
        if user is None:
            raise BadRequestError("Invalid reset token", code="invalid_token")
        user.hashed_password = hash_password(new_password)
        stored.used_at = datetime.now(UTC)
        await self.repo.revoke_all_for_user(user.id)
        await self.db.commit()

    async def change_password(self, user: User, current_password: str, new_password: str) -> None:
        if not verify_password(current_password, user.hashed_password):
            raise UnauthorizedError("Current password is incorrect", code="invalid_credentials")
        user.hashed_password = hash_password(new_password)
        await self.repo.revoke_all_for_user(user.id)
        await self.db.commit()

    async def resend_verification(self, user: User) -> None:
        if user.is_verified:
            return
        await self._send_verification(user)
        await self.db.commit()

    async def _send_verification(self, user: User) -> None:
        raw_token = generate_opaque_token()
        self.db.add(
            EmailVerificationToken(
                user_id=user.id,
                token_hash=hash_token(raw_token),
                expires_at=datetime.now(UTC) + timedelta(hours=24),
            )
        )
        await self.db.flush()
        payload = verification_email(user.full_name, raw_token)
        payload.to = user.email
        await send_email(payload.to, payload.subject, payload.text, payload.html)

    async def _select_workspace(self, user: User, workspace_id: str | uuid.UUID | None) -> Workspace | None:
        query = (
            select(Workspace)
            .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
            .where(WorkspaceMember.user_id == user.id, WorkspaceMember.is_active.is_(True))
        )
        if workspace_id:
            try:
                query = query.where(Workspace.id == uuid.UUID(str(workspace_id)))
            except ValueError as exc:
                raise BadRequestError("Invalid workspace id", code="invalid_workspace") from exc
        return (await self.db.execute(query.order_by(Workspace.created_at.asc()))).scalars().first()

    async def _workspace_memberships(self, user: User) -> list[AuthWorkspace]:
        rows = (
            await self.db.execute(
                select(Workspace, WorkspaceMember.role)
                .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
                .where(WorkspaceMember.user_id == user.id, WorkspaceMember.is_active.is_(True))
                .order_by(Workspace.created_at.asc())
            )
        ).all()
        return [AuthWorkspace(id=str(ws.id), name=ws.name, slug=ws.slug, role=role) for ws, role in rows]

    async def _issue_token_pair(
        self,
        user: User,
        *,
        workspace: Workspace | None,
        family_id: uuid.UUID | None = None,
        preissued_refresh: str | None = None,
    ) -> TokenPair:
        extra = {"workspace_id": str(workspace.id)} if workspace else {}
        access_token = create_token(str(user.id), "access", extra_claims=extra)
        refresh_token = preissued_refresh or create_token(
            str(user.id), "refresh", extra_claims={"family_id": str(family_id or uuid.uuid4()), **extra}
        )
        stored_family = family_id or uuid.uuid4()
        if preissued_refresh:
            stored_family = family_id or uuid.uuid4()
        self.db.add(
            RefreshToken(
                user_id=user.id,
                token_hash=hash_token(refresh_token),
                family_id=stored_family,
                expires_at=datetime.now(UTC) + timedelta(days=settings.jwt_refresh_token_expire_days),
                meta={"workspace_id": extra.get("workspace_id")},
            )
        )
        await self.db.commit()
        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.jwt_access_token_expire_minutes * 60,
            user=AuthUser(id=str(user.id), email=user.email, full_name=user.full_name, is_verified=user.is_verified),
            workspaces=await self._workspace_memberships(user),
        )
