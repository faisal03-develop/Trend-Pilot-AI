from __future__ import annotations

import uuid

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.prompts.schemas import PromptTemplateRead, PromptVersionRead
from app.modules.prompts.service import PromptService
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/prompts", tags=["Prompts"])


@router.get("", response_model=list[PromptTemplateRead])
async def list_prompts(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> list[PromptTemplateRead]:
    return [PromptTemplateRead.model_validate(item) for item in await PromptService(ctx.db).templates(ctx.workspace_id)]


@router.get("/{template_id}/versions", response_model=list[PromptVersionRead])
async def list_prompt_versions(
    template_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> list[PromptVersionRead]:
    from app.modules.prompts.repository import PromptRepository

    return [PromptVersionRead.model_validate(item) for item in await PromptRepository(ctx.db).versions(template_id)]
