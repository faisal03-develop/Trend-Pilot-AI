from __future__ import annotations

import uuid

from app.modules.users.models import User
from app.modules.workspaces.models import Workspace, WorkspaceInvitation, WorkspaceMember
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


class WorkspaceRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_for_user(self, user_id: uuid.UUID) -> list[tuple[Workspace, str, int]]:
        member_count = (
            select(func.count(WorkspaceMember.id))
            .where(WorkspaceMember.workspace_id == Workspace.id, WorkspaceMember.is_active.is_(True))
            .correlate(Workspace)
            .scalar_subquery()
        )
        rows = await self.db.execute(
            select(Workspace, WorkspaceMember.role, member_count)
            .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
            .where(WorkspaceMember.user_id == user_id, WorkspaceMember.is_active.is_(True))
            .order_by(Workspace.created_at.asc())
        )
        return [(row[0], row[1], int(row[2])) for row in rows.all()]

    async def get(self, workspace_id: uuid.UUID) -> Workspace | None:
        return await self.db.get(Workspace, workspace_id)

    async def get_membership(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> WorkspaceMember | None:
        return (
            await self.db.execute(
                select(WorkspaceMember).where(
                    WorkspaceMember.workspace_id == workspace_id,
                    WorkspaceMember.user_id == user_id,
                    WorkspaceMember.is_active.is_(True),
                )
            )
        ).scalar_one_or_none()

    async def list_members(self, workspace_id: uuid.UUID) -> list[tuple[WorkspaceMember, User]]:
        rows = await self.db.execute(
            select(WorkspaceMember, User)
            .join(User, User.id == WorkspaceMember.user_id)
            .where(WorkspaceMember.workspace_id == workspace_id, WorkspaceMember.is_active.is_(True))
            .order_by(WorkspaceMember.created_at.asc())
        )
        return [(row[0], row[1]) for row in rows.all()]

    async def get_member(self, workspace_id: uuid.UUID, member_id: uuid.UUID) -> WorkspaceMember | None:
        return (
            await self.db.execute(
                select(WorkspaceMember).where(
                    WorkspaceMember.id == member_id, WorkspaceMember.workspace_id == workspace_id
                )
            )
        ).scalar_one_or_none()

    async def count_owners(self, workspace_id: uuid.UUID) -> int:
        return int(
            (
                await self.db.execute(
                    select(func.count(WorkspaceMember.id)).where(
                        WorkspaceMember.workspace_id == workspace_id,
                        WorkspaceMember.role == "owner",
                        WorkspaceMember.is_active.is_(True),
                    )
                )
            ).scalar_one()
        )

    async def get_invitation_by_token(self, token_hash: str) -> WorkspaceInvitation | None:
        return (
            await self.db.execute(select(WorkspaceInvitation).where(WorkspaceInvitation.token_hash == token_hash))
        ).scalar_one_or_none()

    async def find_pending_invitation(self, workspace_id: uuid.UUID, email: str) -> WorkspaceInvitation | None:
        return (
            await self.db.execute(
                select(WorkspaceInvitation).where(
                    WorkspaceInvitation.workspace_id == workspace_id,
                    WorkspaceInvitation.email == email.lower(),
                    WorkspaceInvitation.status == "pending",
                )
            )
        ).scalar_one_or_none()

    async def user_by_email(self, email: str) -> User | None:
        return (await self.db.execute(select(User).where(User.email == email.lower()))).scalar_one_or_none()
