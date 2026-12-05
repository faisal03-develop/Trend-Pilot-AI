from __future__ import annotations

import uuid

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.content_templates.schemas import ContentTemplateCreate, ContentTemplateRead
from app.modules.content_templates.service import ContentTemplateService
from app.shared.schemas.common import MessageResponse
from fastapi import APIRouter, Depends, status

router = APIRouter(prefix="/content-templates", tags=["Content Templates"])


@router.get("", response_model=list[ContentTemplateRead])
async def list_templates(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> list[ContentTemplateRead]:
    return [
        ContentTemplateRead.model_validate(item)
        for item in await ContentTemplateService(ctx.db).list_items(ctx.workspace_id)
    ]


@router.post("", response_model=ContentTemplateRead, status_code=status.HTTP_201_CREATED)
async def create_template(
    payload: ContentTemplateCreate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_EDIT)),
) -> ContentTemplateRead:
    return ContentTemplateRead.model_validate(await ContentTemplateService(ctx.db).create(ctx.workspace_id, payload))


@router.delete("/{template_id}", response_model=MessageResponse)
async def delete_template(
    template_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_EDIT)),
) -> MessageResponse:
    await ContentTemplateService(ctx.db).delete(ctx.workspace_id, template_id)
    return MessageResponse(message="Template deleted")
