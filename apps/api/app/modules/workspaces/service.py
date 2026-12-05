from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from app.core.bootstrap import provision_workspace
from app.core.config import settings
from app.core.constants import ROLE_RANK, RoleSlug
from app.core.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.core.logging import get_logger
from app.core.security import generate_opaque_token, hash_token
from app.modules.notifications.email import send_email
from app.modules.users.models import User
from app.modules.workspaces.models import Workspace, WorkspaceInvitation, WorkspaceMember
from app.modules.workspaces.repository import WorkspaceRepository
from app.modules.workspaces.schemas import (
    InvitationCreate,
    InvitationRead,
    MemberRead,
    MemberUpdate,
    WorkspaceCreate,
    WorkspaceRead,
    WorkspaceUpdate,
)
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)


class WorkspaceService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = WorkspaceRepository(db)

    async def list_for_user(self, user: User) -> list[WorkspaceRead]:
        items = await self.repo.list_for_user(user.id)
        return [
            WorkspaceRead.model_validate(ws).model_copy(update={"role": role, "member_count": count})
            for ws, role, count in items
        ]

    async def create(self, user: User, payload: WorkspaceCreate) -> Workspace:
        workspace = await provision_workspace(
            self.db,
            owner=user,
            name=payload.name,
            slug=payload.slug,
            timezone=payload.timezone,
        )
        if payload.description:
            workspace.description = payload.description
        await self.db.commit()
        await self.db.refresh(workspace)
        return workspace

    async def update(self, workspace: Workspace, payload: WorkspaceUpdate) -> Workspace:
        data = payload.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(workspace, field, value)
        await self.db.commit()
        await self.db.refresh(workspace)
        return workspace

    async def delete(self, workspace: Workspace, actor: WorkspaceMember) -> None:
        if actor.role != RoleSlug.OWNER:
            raise ForbiddenError("Only the workspace owner can delete a workspace")
        workspace.is_active = False
        await self.db.commit()

    async def list_members(self, workspace_id: uuid.UUID) -> list[MemberRead]:
        rows = await self.repo.list_members(workspace_id)
        return [
            MemberRead.model_validate(member).model_copy(update={"user_email": user.email, "user_name": user.full_name})
            for member, user in rows
        ]

    async def invite(self, workspace: Workspace, actor: WorkspaceMember, payload: InvitationCreate) -> InvitationRead:
        role = payload.role
        self._ensure_can_assign(actor.role, role)
        email = payload.email.lower().strip()
        existing_member = await self.repo.user_by_email(email)
        if existing_member is not None:
            membership = await self.repo.get_membership(workspace.id, existing_member.id)
            if membership is not None:
                raise ConflictError("This user is already a workspace member", code="already_member")
        pending = await self.repo.find_pending_invitation(workspace.id, email)
        if pending is not None:
            raise ConflictError("An invitation is already pending for this email", code="invitation_pending")
        raw_token = generate_opaque_token()
        invitation = WorkspaceInvitation(
            workspace_id=workspace.id,
            email=email,
            role=role,
            token_hash=hash_token(raw_token),
            invited_by_id=actor.user_id,
            expires_at=datetime.now(UTC) + timedelta(days=7),
            status="pending",
        )
        self.db.add(invitation)
        await self.db.commit()
        await self.db.refresh(invitation)
        link = f"{settings.app_base_url}/invitations/accept?token={raw_token}"
        await send_email(
            email,
            f"You were invited to {workspace.name} on TrendPilot AI",
            f"Join {workspace.name} as {role}: {link}",
            f'<p>Join <strong>{workspace.name}</strong> as {role}: <a href="{link}">Accept invitation</a></p>',
        )
        result = InvitationRead.model_validate(invitation)
        if settings.app_debug and not settings.is_production:
            result = result.model_copy(update={"invite_token": raw_token})
        return result

    async def update_member(
        self, workspace_id: uuid.UUID, actor: WorkspaceMember, member_id: uuid.UUID, payload: MemberUpdate
    ) -> MemberRead:
        member = await self.repo.get_member(workspace_id, member_id)
        if member is None:
            raise NotFoundError("Workspace member not found", code="member_not_found")
        if member.role == RoleSlug.OWNER:
            raise ForbiddenError("The workspace owner role cannot be changed", code="cannot_modify_owner")
        self._ensure_can_assign(actor.role, payload.role)
        if member.role == RoleSlug.ADMIN and actor.role != RoleSlug.OWNER:
            raise ForbiddenError("Only the owner can change another admin's role")
        member.role = payload.role
        await self.db.commit()
        user = await self.db.get(User, member.user_id)
        return MemberRead.model_validate(member).model_copy(
            update={"user_email": user.email if user else None, "user_name": user.full_name if user else None}
        )

    async def remove_member(self, workspace_id: uuid.UUID, actor: WorkspaceMember, member_id: uuid.UUID) -> None:
        member = await self.repo.get_member(workspace_id, member_id)
        if member is None:
            raise NotFoundError("Workspace member not found", code="member_not_found")
        if member.role == RoleSlug.OWNER:
            raise ForbiddenError("The workspace owner cannot be removed", code="cannot_remove_owner")
        if member.user_id == actor.user_id:
            raise BadRequestError("Use the leave-workspace action to remove yourself", code="cannot_remove_self")
        if ROLE_RANK.get(actor.role, 0) <= ROLE_RANK.get(member.role, 0):
            raise ForbiddenError("You cannot remove a member at or above your role")
        member.is_active = False
        await self.db.commit()

    async def accept_invitation(self, user: User, raw_token: str) -> Workspace:
        invitation = await self.repo.get_invitation_by_token(hash_token(raw_token))
        if invitation is None or invitation.status != "pending":
            raise BadRequestError("Invalid or already accepted invitation", code="invalid_invitation")
        if invitation.expires_at <= datetime.now(UTC):
            invitation.status = "expired"
            await self.db.commit()
            raise BadRequestError("Invitation has expired", code="invitation_expired")
        if invitation.email.lower() != user.email.lower():
            raise ForbiddenError(
                "This invitation was issued to a different email address", code="invitation_email_mismatch"
            )
        existing = await self.repo.get_membership(invitation.workspace_id, user.id)
        if existing is None:
            self.db.add(
                WorkspaceMember(
                    workspace_id=invitation.workspace_id,
                    user_id=user.id,
                    role=invitation.role,
                    invited_by_id=invitation.invited_by_id,
                    joined_at=datetime.now(UTC),
                )
            )
        invitation.status = "accepted"
        invitation.accepted_at = datetime.now(UTC)
        await self.db.commit()
        workspace = await self.repo.get(invitation.workspace_id)
        if workspace is None:
            raise NotFoundError("Workspace not found", code="workspace_not_found")
        return workspace

    def _ensure_can_assign(self, actor_role: str, target_role: str) -> None:
        if target_role == RoleSlug.OWNER:
            raise ForbiddenError("Ownership transfer must be performed by the owner", code="cannot_assign_owner")
        if ROLE_RANK.get(actor_role, 0) <= ROLE_RANK.get(target_role, 0):
            raise ForbiddenError("You cannot grant a role at or above your own role", code="privilege_escalation")
