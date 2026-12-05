from __future__ import annotations

import uuid

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.workspaces.schemas import InvitationCreate, InvitationRead, MemberRead, MemberUpdate
from app.modules.workspaces.service import WorkspaceService
from app.shared.schemas.common import MessageResponse
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/team", tags=["Team"])


@router.get("/members", response_model=list[MemberRead])
async def list_members(
    ctx: WorkspaceContext = Depends(require_permission(Permission.MEMBER_VIEW)),
) -> list[MemberRead]:
    return await WorkspaceService(ctx.db).list_members(ctx.workspace_id)


@router.post("/invitations", response_model=InvitationRead, status_code=201)
async def invite_member(
    payload: InvitationCreate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.MEMBER_INVITE)),
) -> InvitationRead:
    return await WorkspaceService(ctx.db).invite(ctx.workspace, ctx.member, payload)


@router.patch("/members/{member_id}", response_model=MemberRead)
async def update_member(
    member_id: uuid.UUID,
    payload: MemberUpdate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.MEMBER_MANAGE)),
) -> MemberRead:
    return await WorkspaceService(ctx.db).update_member(ctx.workspace_id, ctx.member, member_id, payload)


@router.delete("/members/{member_id}", response_model=MessageResponse)
async def remove_member(
    member_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.MEMBER_MANAGE)),
) -> MessageResponse:
    await WorkspaceService(ctx.db).remove_member(ctx.workspace_id, ctx.member, member_id)
    return MessageResponse(message="Member removed")
