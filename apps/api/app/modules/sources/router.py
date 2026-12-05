from __future__ import annotations

import uuid

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.collectors.service import CollectionService
from app.modules.sources.schemas import (
    CollectResponse,
    SourceCreate,
    SourceRead,
    SourceUpdate,
    SyncLogRead,
)
from app.modules.sources.service import SourceService
from app.shared.schemas.common import MessageResponse
from fastapi import APIRouter, Depends, Query, status

router = APIRouter(prefix="/sources", tags=["Sources"])


@router.get("/types", response_model=list[dict])
async def source_types() -> list[dict]:
    return SourceService.supported_types()


@router.get("", response_model=list[SourceRead])
async def list_sources(
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
    source_type: str | None = Query(default=None),
    enabled: bool | None = Query(default=None),
) -> list[SourceRead]:
    sources = await SourceService(ctx.db).list_items(ctx.workspace_id, source_type, enabled)
    return [SourceRead.model_validate(item) for item in sources]


@router.get("/configurations", response_model=list[SourceRead])
async def list_configurations(
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
) -> list[SourceRead]:
    return [
        SourceRead.model_validate(item) for item in await SourceService(ctx.db).list_items(ctx.workspace_id, None, None)
    ]


@router.post("/configurations", response_model=SourceRead, status_code=status.HTTP_201_CREATED)
async def create_configuration(
    payload: SourceCreate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_MANAGE)),
) -> SourceRead:
    source = await SourceService(ctx.db).create(ctx.workspace_id, ctx.user.id, payload)
    return SourceRead.model_validate(source)


@router.patch("/configurations/{source_id}", response_model=SourceRead)
async def update_configuration(
    source_id: uuid.UUID,
    payload: SourceUpdate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_MANAGE)),
) -> SourceRead:
    source = await SourceService(ctx.db).get(ctx.workspace_id, source_id)
    return SourceRead.model_validate(await SourceService(ctx.db).update(source, payload))


@router.delete("/configurations/{source_id}", response_model=MessageResponse)
async def delete_configuration(
    source_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_MANAGE)),
) -> MessageResponse:
    source = await SourceService(ctx.db).get(ctx.workspace_id, source_id)
    await SourceService(ctx.db).delete(source)
    return MessageResponse(message="Source deleted")


@router.get("/{source_id}", response_model=SourceRead)
async def get_source(
    source_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
) -> SourceRead:
    return SourceRead.model_validate(await SourceService(ctx.db).get(ctx.workspace_id, source_id))


@router.post("/{source_id}/collect", response_model=CollectResponse, status_code=status.HTTP_202_ACCEPTED)
async def collect_source(
    source_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_COLLECT)),
    sync: bool = Query(default=False, description="Run inline (development/testing only)"),
) -> CollectResponse:
    source = await SourceService(ctx.db).get(ctx.workspace_id, source_id)
    job = await CollectionService(ctx.db).trigger(source, actor_id=ctx.user.id, trigger="manual", sync=sync)
    return CollectResponse(
        job_id=job.id,
        status=job.status,
        message="Collection completed" if sync else "Collection queued",
    )


@router.get("/{source_id}/logs", response_model=list[SyncLogRead])
async def source_logs(
    source_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.SOURCE_VIEW)),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[SyncLogRead]:
    logs = await SourceService(ctx.db).logs(ctx.workspace_id, source_id, limit)
    return [SyncLogRead.model_validate(item) for item in logs]
