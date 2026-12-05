from __future__ import annotations

import uuid

from app.api.dependencies.auth import CurrentUser, DbSession
from app.api.dependencies.workspace import WorkspaceContext, get_workspace_context, require_permission
from app.core.permissions import Permission
from app.modules.workspaces.schemas import (
    InvitationAccept,
    InvitationCreate,
    InvitationRead,
    MemberRead,
    MemberUpdate,
    WorkspaceCreate,
    WorkspaceRead,
    WorkspaceUpdate,
)
from app.modules.workspaces.service import WorkspaceService
from app.shared.schemas.common import MessageResponse
from fastapi import APIRouter, Depends, status

router = APIRouter(prefix="/workspaces", tags=["Workspaces"])


@router.get("", response_model=list[WorkspaceRead])
async def list_workspaces(user: CurrentUser, db: DbSession) -> list[WorkspaceRead]:
    return await WorkspaceService(db).list_for_user(user)


@router.post("", response_model=WorkspaceRead, status_code=status.HTTP_201_CREATED)
async def create_workspace(payload: WorkspaceCreate, user: CurrentUser, db: DbSession) -> WorkspaceRead:
    workspace = await WorkspaceService(db).create(user, payload)
    return WorkspaceRead.model_validate(workspace).model_copy(update={"role": "owner", "member_count": 1})


@router.post("/invitations/accept", response_model=WorkspaceRead)
async def accept_invitation(payload: InvitationAccept, user: CurrentUser, db: DbSession) -> WorkspaceRead:
    workspace = await WorkspaceService(db).accept_invitation(user, payload.token)
    role = await WorkspaceService(db).repo.get_membership(workspace.id, user.id)
    return WorkspaceRead.model_validate(workspace).model_copy(update={"role": role.role if role else None})


@router.get("/{workspace_id}", response_model=WorkspaceRead)
async def get_workspace(ctx: WorkspaceContext = Depends(get_workspace_context)) -> WorkspaceRead:
    members = await WorkspaceService(ctx.db).list_members(ctx.workspace_id)
    return WorkspaceRead.model_validate(ctx.workspace).model_copy(
        update={"role": ctx.member.role, "member_count": len(members)}
    )


@router.patch("/{workspace_id}", response_model=WorkspaceRead)
async def update_workspace(
    payload: WorkspaceUpdate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.WORKSPACE_MANAGE)),
) -> WorkspaceRead:
    workspace = await WorkspaceService(ctx.db).update(ctx.workspace, payload)
    return WorkspaceRead.model_validate(workspace).model_copy(update={"role": ctx.member.role})


@router.delete("/{workspace_id}", response_model=MessageResponse)
async def delete_workspace(
    ctx: WorkspaceContext = Depends(require_permission(Permission.WORKSPACE_MANAGE)),
) -> MessageResponse:
    await WorkspaceService(ctx.db).delete(ctx.workspace, ctx.member)
    return MessageResponse(message="Workspace deactivated")


@router.get("/{workspace_id}/members", response_model=list[MemberRead])
async def list_members(
    ctx: WorkspaceContext = Depends(require_permission(Permission.MEMBER_VIEW)),
) -> list[MemberRead]:
    return await WorkspaceService(ctx.db).list_members(ctx.workspace_id)


@router.post("/{workspace_id}/invitations", response_model=InvitationRead, status_code=201)
async def create_invitation(
    payload: InvitationCreate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.MEMBER_INVITE)),
) -> InvitationRead:
    return await WorkspaceService(ctx.db).invite(ctx.workspace, ctx.member, payload)


@router.patch("/{workspace_id}/members/{member_id}", response_model=MemberRead)
async def update_member(
    member_id: uuid.UUID,
    payload: MemberUpdate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.MEMBER_MANAGE)),
) -> MemberRead:
    return await WorkspaceService(ctx.db).update_member(ctx.workspace_id, ctx.member, member_id, payload)


@router.delete("/{workspace_id}/members/{member_id}", response_model=MessageResponse)
async def remove_member(
    member_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.MEMBER_MANAGE)),
) -> MessageResponse:
    await WorkspaceService(ctx.db).remove_member(ctx.workspace_id, ctx.member, member_id)
    return MessageResponse(message="Member removed")
