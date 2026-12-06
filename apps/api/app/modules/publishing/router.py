from __future__ import annotations

import uuid
from datetime import datetime

from app.api.dependencies.pagination import PaginationDep
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.content.models import ContentPost
from app.modules.publishing.schemas import (
    CalendarEntry,
    PublishedPostRead,
    PublishingJobRead,
    PublishRequest,
    PublishResponse,
    ReconcileRequest,
    RescheduleRequest,
    ScheduledPostRead,
    ScheduleRequest,
)
from app.modules.publishing.service import PublishingService
from app.modules.social_accounts.models import SocialAccount
from app.shared.schemas.common import MessageResponse, Page
from fastapi import APIRouter, Depends, Query, status

router = APIRouter(prefix="/publishing", tags=["Publishing"])
scheduling_router = APIRouter(prefix="/schedule", tags=["Scheduling"])


@router.post("/publish", response_model=PublishResponse, status_code=status.HTTP_202_ACCEPTED)
async def publish(
    payload: PublishRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_PUBLISH)),
    sync: bool = Query(default=False, description="Execute inline (development/testing only)"),
) -> PublishResponse:
    service = PublishingService(ctx.db)
    job = await service.publish_now(ctx.workspace_id, ctx.user.id, payload, sync=sync)
    published = await service.repo.published_for_job(job.id)
    if job.status == "published":
        message = "Published"
    elif job.status == "needs_reconciliation":
        message = "The publish result is ambiguous. Check the platform before retrying."
    elif job.status == "failed":
        message = job.last_error or "Publishing failed"
    else:
        message = f"Publishing job {job.status}"
    return PublishResponse(
        job_id=job.id,
        status=job.status,
        message=message,
        published_post=PublishedPostRead.model_validate(published) if published is not None else None,
    )


@router.get("/jobs", response_model=Page[PublishingJobRead])
async def list_jobs(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
    status_filter: str | None = Query(default=None, alias="status"),
) -> Page[PublishingJobRead]:
    items, total = await PublishingService(ctx.db).repo.list_jobs(
        ctx.workspace_id, (pagination.page - 1) * pagination.page_size, pagination.page_size, status_filter
    )
    return Page.build(
        [PublishingJobRead.model_validate(item) for item in items],
        total,
        pagination.page,
        pagination.page_size,
    )


@router.get("/jobs/{job_id}", response_model=PublishingJobRead)
async def get_job(
    job_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> PublishingJobRead:
    job = await PublishingService(ctx.db).repo.get_job(ctx.workspace_id, job_id)
    if job is None:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Publishing job not found", code="publishing_job_not_found")
    return PublishingJobRead.model_validate(job)


@router.post("/jobs/{job_id}/reconcile", response_model=PublishingJobRead)
async def reconcile(
    job_id: uuid.UUID,
    payload: ReconcileRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_PUBLISH)),
) -> PublishingJobRead:
    return PublishingJobRead.model_validate(
        await PublishingService(ctx.db).reconcile(ctx.workspace_id, job_id, ctx.user.id, payload)
    )


@router.post("/jobs/{job_id}/cancel", response_model=PublishingJobRead)
async def cancel_job(
    job_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_PUBLISH)),
) -> PublishingJobRead:
    return PublishingJobRead.model_validate(await PublishingService(ctx.db).cancel(ctx.workspace_id, job_id))


@router.get("/published", response_model=list[PublishedPostRead])
async def published_for_content(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
    content_id: uuid.UUID | None = Query(default=None),
) -> list[PublishedPostRead]:
    repo = PublishingService(ctx.db).repo
    if content_id is None:
        items = await repo.list_published(ctx.workspace_id)
    else:
        items = [
            item
            for item in await repo.published_for_content(content_id)
            if item.workspace_id == ctx.workspace_id
        ]
    results: list[PublishedPostRead] = []
    for item in items:
        read = PublishedPostRead.model_validate(item)
        post = await ctx.db.get(ContentPost, item.content_post_id)
        account = await ctx.db.get(SocialAccount, item.social_account_id)
        read.content_title = post.title if post is not None else None
        read.format = post.format if post is not None else None
        read.platform = account.platform if account is not None else None
        results.append(read)
    return results


@router.get("/calendar", response_model=list[CalendarEntry])
async def calendar(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
    date_from: datetime = Query(...),
    date_to: datetime = Query(...),
) -> list[CalendarEntry]:
    scheduled = await PublishingService(ctx.db).repo.calendar(ctx.workspace_id, date_from, date_to)
    entries: list[CalendarEntry] = []
    for item in scheduled:
        post = await ctx.db.get(ContentPost, item.content_post_id)
        entries.append(
            CalendarEntry(
                id=item.id,
                content_id=item.content_post_id,
                title=post.title if post else "Untitled",
                scheduled_for=item.scheduled_for,
                timezone=item.timezone,
                status=item.status,
                social_account_id=item.social_account_id,
                format=post.format if post else "text",
            )
        )
    return entries


@router.post("/schedule", response_model=ScheduledPostRead, status_code=201)
async def schedule_post(
    payload: ScheduleRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_PUBLISH)),
) -> ScheduledPostRead:
    return ScheduledPostRead.model_validate(
        await PublishingService(ctx.db).schedule(ctx.workspace_id, ctx.user.id, payload)
    )


@scheduling_router.get("", response_model=Page[ScheduledPostRead])
async def list_scheduled(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
    status_filter: str | None = Query(default=None, alias="status"),
) -> Page[ScheduledPostRead]:
    items, total = await PublishingService(ctx.db).repo.scheduled(
        ctx.workspace_id, (pagination.page - 1) * pagination.page_size, pagination.page_size, status_filter
    )
    return Page.build(
        [ScheduledPostRead.model_validate(item) for item in items],
        total,
        pagination.page,
        pagination.page_size,
    )


@scheduling_router.patch("/{scheduled_id}", response_model=ScheduledPostRead)
async def reschedule(
    scheduled_id: uuid.UUID,
    payload: RescheduleRequest,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_PUBLISH)),
) -> ScheduledPostRead:
    return ScheduledPostRead.model_validate(
        await PublishingService(ctx.db).reschedule(ctx.workspace_id, scheduled_id, payload.scheduled_for)
    )


@scheduling_router.delete("/{scheduled_id}", response_model=MessageResponse)
async def cancel_scheduled(
    scheduled_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_PUBLISH)),
) -> MessageResponse:
    await PublishingService(ctx.db).cancel_scheduled(ctx.workspace_id, scheduled_id)
    return MessageResponse(message="Scheduled post cancelled")
