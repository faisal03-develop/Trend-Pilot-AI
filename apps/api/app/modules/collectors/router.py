from __future__ import annotations

import uuid

from app.api.dependencies.pagination import PaginationDep
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.collectors.repository import CollectionRepository
from app.modules.collectors.schemas import CollectAllResponse, CollectionJobRead
from app.modules.collectors.service import CollectionService
from app.modules.sources.service import SourceService
from app.shared.schemas.common import Page
from fastapi import APIRouter, Depends, Query, status

router = APIRouter(prefix="/collections", tags=["Collections"])


@router.get("", response_model=Page[CollectionJobRead])
async def list_jobs(
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
) -> Page[CollectionJobRead]:
    jobs = await CollectionRepository(ctx.db).recent_jobs(
        ctx.workspace_id, limit=pagination.page * pagination.page_size
    )
    items = jobs[(pagination.page - 1) * pagination.page_size : pagination.page * pagination.page_size]
    total = len(jobs)
    return Page.build(
        [CollectionJobRead.model_validate(item) for item in items],
        total,
        pagination.page,
        pagination.page_size,
    )


@router.post("/run", response_model=CollectAllResponse, status_code=status.HTTP_202_ACCEPTED)
async def run_all_collections(
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_COLLECT)),
    sync: bool = Query(default=False),
) -> CollectAllResponse:
    sources = await SourceService(ctx.db).list_items(ctx.workspace_id, None, True)
    service = CollectionService(ctx.db)
    job_ids = []
    for source in sources:
        job = await service.trigger(source, actor_id=ctx.user.id, trigger="manual", sync=sync)
        job_ids.append(job.id)
    return CollectAllResponse(
        jobs_queued=len(job_ids),
        job_ids=job_ids,
        message=("Collections completed" if sync else "Collections queued")
        if job_ids
        else "No enabled sources to collect",
    )


@router.get("/{job_id}", response_model=CollectionJobRead)
async def get_job(
    job_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
) -> CollectionJobRead:
    from app.core.exceptions import NotFoundError

    job = await CollectionRepository(ctx.db).get_job(ctx.workspace_id, job_id)
    if job is None:
        raise NotFoundError("Collection job not found", code="collection_job_not_found")
    return CollectionJobRead.model_validate(job)
