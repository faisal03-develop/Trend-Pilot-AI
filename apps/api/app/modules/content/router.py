from __future__ import annotations

import uuid

from app.api.dependencies.pagination import PaginationDep
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.content.quality_checks import detect_unsupported_claims, evaluate_content
from app.modules.content.schemas import (
    ContentCreate,
    ContentGenerateRequest,
    ContentRead,
    ContentSourceInput,
    ContentUpdate,
    ContentVersionRead,
    IdeaGenerateRequest,
    IdeaRead,
    SubmitReviewRequest,
)
from app.modules.content.service import ContentService
from app.shared.enums.status import ContentFormat
from app.shared.schemas.common import MessageResponse, Page
from fastapi import APIRouter, Depends, Query, status

router = APIRouter(prefix="/content", tags=["Content"])
ideas_router = APIRouter(prefix="/ideas", tags=["Content Ideas"])


@router.post("/preview", response_model=dict)
async def preview_content(
    payload: ContentGenerateRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_CREATE)),
) -> dict:
    return await ContentService(ctx.db).preview(ctx.workspace_id, ctx.user.id, payload)


@router.post("/generate", response_model=ContentRead, status_code=status.HTTP_201_CREATED)
async def generate_content(
    payload: ContentGenerateRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_CREATE)),
) -> ContentRead:
    return ContentRead.model_validate(await ContentService(ctx.db).generate(ctx.workspace_id, ctx.user.id, payload))


@router.post("", response_model=ContentRead, status_code=status.HTTP_201_CREATED)
async def create_content(
    payload: ContentCreate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_CREATE)),
) -> ContentRead:
    return ContentRead.model_validate(
        await ContentService(ctx.db).create(ctx.workspace_id, ctx.user.id, payload)
    )


@router.get("", response_model=Page[ContentRead])
async def list_content(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
    status_filter: str | None = Query(default=None, alias="status"),
    format_filter: ContentFormat | None = Query(default=None, alias="format"),
    trend_id: uuid.UUID | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
) -> Page[ContentRead]:
    items, total = await ContentService(ctx.db).list_items(
        ctx.workspace_id,
        status=status_filter,
        format_=str(format_filter) if format_filter else None,
        trend_id=trend_id,
        search=search,
        page=pagination.page,
        page_size=pagination.page_size,
    )
    return Page.build(
        [ContentRead.model_validate(item) for item in items],
        total,
        pagination.page,
        pagination.page_size,
    )


@router.get("/{content_id}", response_model=ContentRead)
async def get_content(
    content_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> ContentRead:
    return ContentRead.model_validate(await ContentService(ctx.db).get(ctx.workspace_id, content_id))


@router.patch("/{content_id}", response_model=ContentRead)
async def update_content(
    content_id: uuid.UUID,
    payload: ContentUpdate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_EDIT)),
) -> ContentRead:
    return ContentRead.model_validate(
        await ContentService(ctx.db).update(ctx.workspace_id, content_id, ctx.user.id, payload)
    )


@router.post("/{content_id}/regenerate", response_model=ContentRead)
async def regenerate_content(
    content_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_CREATE)),
) -> ContentRead:
    return ContentRead.model_validate(
        await ContentService(ctx.db).regenerate(ctx.workspace_id, content_id, ctx.user.id)
    )


@router.post("/{content_id}/duplicate", response_model=ContentRead, status_code=201)
async def duplicate_content(
    content_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_CREATE)),
) -> ContentRead:
    return ContentRead.model_validate(await ContentService(ctx.db).duplicate(ctx.workspace_id, content_id, ctx.user.id))


@router.get("/{content_id}/versions", response_model=list[ContentVersionRead])
async def list_versions(
    content_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> list[ContentVersionRead]:
    return [
        ContentVersionRead.model_validate(item)
        for item in await ContentService(ctx.db).versions(ctx.workspace_id, content_id)
    ]


@router.post("/{content_id}/submit-review", response_model=ContentRead)
async def submit_review(
    content_id: uuid.UUID,
    payload: SubmitReviewRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_EDIT)),
) -> ContentRead:
    return ContentRead.model_validate(
        await ContentService(ctx.db).submit_review(ctx.workspace_id, content_id, ctx.user.id, payload)
    )


@router.post("/{content_id}/sources", response_model=ContentRead)
async def add_sources(
    content_id: uuid.UUID,
    payload: list[ContentSourceInput],
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_EDIT)),
) -> ContentRead:
    return ContentRead.model_validate(await ContentService(ctx.db).add_sources(ctx.workspace_id, content_id, payload))


@router.post("/{content_id}/variants", response_model=list[dict])
async def generate_variants(
    content_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_CREATE)),
    count: int = Query(default=3, ge=1, le=5),
) -> list[dict]:
    return await ContentService(ctx.db).generate_variants(ctx.workspace_id, content_id, ctx.user.id, count)


@router.get("/{content_id}/quality", response_model=dict)
async def quality_report(
    content_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> dict:
    post = await ContentService(ctx.db).get(ctx.workspace_id, content_id)
    result = evaluate_content(
        title=post.title,
        hook=post.hook,
        body=post.body,
        conclusion=post.conclusion,
        hashtags=post.hashtags,
        sources=post.sources,
    )
    report = result.as_report()
    report["unsupported_claims"] = detect_unsupported_claims(post.body or "", post.sources or [])
    return report


@router.delete("/{content_id}", response_model=MessageResponse)
async def delete_content(
    content_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_DELETE)),
) -> MessageResponse:
    await ContentService(ctx.db).delete(ctx.workspace_id, content_id)
    return MessageResponse(message="Content deleted")


# ---- Ideas ------------------------------------------------------------------


@ideas_router.post("/generate", response_model=list[IdeaRead], status_code=201)
async def generate_ideas(
    payload: IdeaGenerateRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_CREATE)),
) -> list[IdeaRead]:
    ideas = await ContentService(ctx.db).generate_ideas(ctx.workspace_id, ctx.user.id, payload)
    return [IdeaRead.model_validate(item) for item in ideas]


@ideas_router.get("", response_model=Page[IdeaRead])
async def list_ideas(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
) -> Page[IdeaRead]:
    items, total = await ContentService(ctx.db).repo.list_ideas(
        ctx.workspace_id, (pagination.page - 1) * pagination.page_size, pagination.page_size
    )
    return Page.build([IdeaRead.model_validate(item) for item in items], total, pagination.page, pagination.page_size)


@ideas_router.get("/{idea_id}", response_model=IdeaRead)
async def get_idea(
    idea_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> IdeaRead:
    idea = await ContentService(ctx.db).repo.get_idea(ctx.workspace_id, idea_id)
    if idea is None:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Content idea not found", code="idea_not_found")
    return IdeaRead.model_validate(idea)


@ideas_router.delete("/{idea_id}", response_model=MessageResponse)
async def delete_idea(
    idea_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_DELETE)),
) -> MessageResponse:
    idea = await ContentService(ctx.db).repo.get_idea(ctx.workspace_id, idea_id)
    if idea is None:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Content idea not found", code="idea_not_found")
    await ctx.db.delete(idea)
    await ctx.db.commit()
    return MessageResponse(message="Idea deleted")
