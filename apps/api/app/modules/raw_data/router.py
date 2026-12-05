from __future__ import annotations

import uuid

from app.api.dependencies.pagination import PaginationDep
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.raw_data.schemas import CollectionErrorRead, CollectionJobRead, RawItemRead
from app.modules.raw_data.service import RawDataService
from app.shared.schemas.common import Page
from fastapi import APIRouter, Depends, Query

router = APIRouter(prefix="/raw-data", tags=["Raw Data"])


@router.get("/items", response_model=Page[RawItemRead])
async def list_items(
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
    source_id: uuid.UUID | None = Query(default=None),
    trend_id: uuid.UUID | None = Query(default=None),
) -> Page[RawItemRead]:
    items, total = await RawDataService(ctx.db).list_items(
        ctx.workspace_id, source_id, trend_id, pagination.page, pagination.page_size
    )
    return Page.build(
        [RawItemRead.model_validate(item) for item in items],
        total,
        pagination.page,
        pagination.page_size,
    )


@router.get("/items/{item_id}", response_model=RawItemRead)
async def get_item(
    item_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
) -> RawItemRead:
    return RawItemRead.model_validate(await RawDataService(ctx.db).get(ctx.workspace_id, item_id))


@router.get("/jobs", response_model=Page[CollectionJobRead])
async def list_jobs(
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
) -> Page[CollectionJobRead]:
    items, total = await RawDataService(ctx.db).jobs(ctx.workspace_id, pagination.page, pagination.page_size)
    return Page.build(
        [CollectionJobRead.model_validate(item) for item in items],
        total,
        pagination.page,
        pagination.page_size,
    )


@router.get("/jobs/{job_id}", response_model=CollectionJobRead)
async def get_job(
    job_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
) -> CollectionJobRead:
    return CollectionJobRead.model_validate(await RawDataService(ctx.db).job(ctx.workspace_id, job_id))


@router.get("/jobs/{job_id}/errors", response_model=list[CollectionErrorRead])
async def job_errors(
    job_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
) -> list[CollectionErrorRead]:
    await RawDataService(ctx.db).job(ctx.workspace_id, job_id)
    from app.modules.raw_data.repository import RawDataRepository

    return [CollectionErrorRead.model_validate(item) for item in await RawDataRepository(ctx.db).errors(job_id)]
