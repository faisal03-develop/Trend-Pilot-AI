from __future__ import annotations

import uuid

from app.api.dependencies.pagination import PaginationDep
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.approvals.schemas import (
    ApprovalCommentRead,
    ApprovalRead,
    CommentCreate,
    DecisionRequest,
)
from app.modules.approvals.service import ApprovalService
from app.shared.schemas.common import Page
from fastapi import APIRouter, Depends, Query

router = APIRouter(prefix="/approvals", tags=["Approvals"])


@router.get("", response_model=Page[ApprovalRead])
async def list_approvals(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
    status: str | None = Query(default=None),
) -> Page[ApprovalRead]:
    items, total = await ApprovalService(ctx.db).list_items(
        ctx.workspace_id, status, pagination.page, pagination.page_size
    )
    result = []
    for item in items:
        detail = await ApprovalService(ctx.db).get(ctx.workspace_id, item.id)
        result.append(ApprovalRead.model_validate(detail))
    return Page.build(result, total, pagination.page, pagination.page_size)


@router.get("/{approval_id}", response_model=ApprovalRead)
async def get_approval(
    approval_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> ApprovalRead:
    return ApprovalRead.model_validate(await ApprovalService(ctx.db).get(ctx.workspace_id, approval_id))


@router.post("/{approval_id}/approve", response_model=ApprovalRead)
async def approve(
    approval_id: uuid.UUID,
    payload: DecisionRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_APPROVE)),
) -> ApprovalRead:
    await ApprovalService(ctx.db).approve(ctx.workspace_id, approval_id, ctx.user.id, payload.comment)
    return ApprovalRead.model_validate(await ApprovalService(ctx.db).get(ctx.workspace_id, approval_id))


@router.post("/{approval_id}/reject", response_model=ApprovalRead)
async def reject(
    approval_id: uuid.UUID,
    payload: DecisionRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_APPROVE)),
) -> ApprovalRead:
    await ApprovalService(ctx.db).reject(ctx.workspace_id, approval_id, ctx.user.id, payload.comment)
    return ApprovalRead.model_validate(await ApprovalService(ctx.db).get(ctx.workspace_id, approval_id))


@router.post("/{approval_id}/request-changes", response_model=ApprovalRead)
async def request_changes(
    approval_id: uuid.UUID,
    payload: DecisionRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_APPROVE)),
) -> ApprovalRead:
    await ApprovalService(ctx.db).request_changes(ctx.workspace_id, approval_id, ctx.user.id, payload.comment)
    return ApprovalRead.model_validate(await ApprovalService(ctx.db).get(ctx.workspace_id, approval_id))


@router.post("/{approval_id}/comments", response_model=ApprovalCommentRead)
async def add_comment(
    approval_id: uuid.UUID,
    payload: CommentCreate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> ApprovalCommentRead:
    comment = await ApprovalService(ctx.db).add_comment(ctx.workspace_id, approval_id, ctx.user.id, payload.body)
    return ApprovalCommentRead.model_validate(comment)
