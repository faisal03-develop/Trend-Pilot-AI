from __future__ import annotations

import uuid

from app.api.dependencies.pagination import PaginationDep
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.notifications.schemas import (
    NotificationPreferenceRead,
    NotificationPreferencesUpdate,
    NotificationRead,
    UnreadCount,
)
from app.modules.notifications.service import NotificationService
from app.shared.schemas.common import MessageResponse, Page
from fastapi import APIRouter, Depends, Query

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=Page[NotificationRead])
async def list_notifications(
    ctx: WorkspaceContext = Depends(require_permission(Permission.NOTIFICATION_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
    unread_only: bool = Query(default=False),
) -> Page[NotificationRead]:
    items, total = await NotificationService(ctx.db).list_items(
        ctx.workspace_id,
        ctx.user.id,
        unread_only=unread_only,
        page=pagination.page,
        page_size=pagination.page_size,
    )
    return Page.build(
        [NotificationRead.model_validate(item) for item in items],
        total,
        pagination.page,
        pagination.page_size,
    )


@router.get("/unread-count", response_model=UnreadCount)
async def unread_count(
    ctx: WorkspaceContext = Depends(require_permission(Permission.NOTIFICATION_VIEW)),
) -> UnreadCount:
    return UnreadCount(unread=await NotificationService(ctx.db).unread_count(ctx.workspace_id, ctx.user.id))


@router.patch("/{notification_id}/read", response_model=NotificationRead)
async def mark_read(
    notification_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.NOTIFICATION_VIEW)),
) -> NotificationRead:
    return NotificationRead.model_validate(
        await NotificationService(ctx.db).mark_read(ctx.workspace_id, ctx.user.id, notification_id)
    )


@router.post("/read-all", response_model=MessageResponse)
async def mark_all_read(
    ctx: WorkspaceContext = Depends(require_permission(Permission.NOTIFICATION_VIEW)),
) -> MessageResponse:
    count = await NotificationService(ctx.db).mark_all_read(ctx.workspace_id, ctx.user.id)
    return MessageResponse(message=f"{count} notifications marked as read")


@router.get("/preferences", response_model=list[NotificationPreferenceRead])
async def get_preferences(
    ctx: WorkspaceContext = Depends(require_permission(Permission.NOTIFICATION_VIEW)),
) -> list[NotificationPreferenceRead]:
    return [
        NotificationPreferenceRead.model_validate(item)
        for item in await NotificationService(ctx.db).preferences(ctx.workspace_id, ctx.user.id)
    ]


@router.patch("/preferences", response_model=list[NotificationPreferenceRead])
async def update_preferences(
    payload: NotificationPreferencesUpdate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.NOTIFICATION_MANAGE)),
) -> list[NotificationPreferenceRead]:
    items = await NotificationService(ctx.db).update_preferences(ctx.workspace_id, ctx.user.id, payload.preferences)
    return [NotificationPreferenceRead.model_validate(item) for item in items]
