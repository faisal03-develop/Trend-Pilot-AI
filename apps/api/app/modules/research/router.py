from __future__ import annotations

import uuid

from app.api.dependencies.pagination import PaginationDep
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.research.schemas import ResearchCreate, ResearchReportRead, ResearchReportSummary
from app.modules.research.service import ResearchService
from app.shared.schemas.common import Page
from fastapi import APIRouter, Depends, Query, status

router = APIRouter(prefix="/research", tags=["Research"])


@router.post("", response_model=ResearchReportRead, status_code=status.HTTP_201_CREATED)
async def create_research(
    payload: ResearchCreate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.RESEARCH_GENERATE)),
) -> ResearchReportRead:
    report = await ResearchService(ctx.db).generate(ctx.workspace_id, ctx.user.id, payload)
    return ResearchReportRead.model_validate(report)


@router.get("", response_model=Page[ResearchReportSummary])
async def list_research(
    ctx: WorkspaceContext = Depends(require_permission(Permission.RESEARCH_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
    trend_id: uuid.UUID | None = Query(default=None),
) -> Page[ResearchReportSummary]:
    reports, total = await ResearchService(ctx.db).list_items(
        ctx.workspace_id, trend_id, pagination.page, pagination.page_size
    )
    return Page.build(
        [ResearchReportSummary.model_validate(item) for item in reports],
        total,
        pagination.page,
        pagination.page_size,
    )


@router.get("/{research_id}", response_model=ResearchReportRead)
async def get_research(
    research_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.RESEARCH_VIEW)),
) -> ResearchReportRead:
    return ResearchReportRead.model_validate(await ResearchService(ctx.db).get(ctx.workspace_id, research_id))


@router.post("/{research_id}/regenerate", response_model=ResearchReportRead)
async def regenerate_research(
    research_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.RESEARCH_GENERATE)),
) -> ResearchReportRead:
    report = await ResearchService(ctx.db).regenerate(ctx.workspace_id, ctx.user.id, research_id)
    return ResearchReportRead.model_validate(report)
