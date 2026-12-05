"""Idempotent collection pipeline: fetch, normalize, deduplicate and persist."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from app.core.logging import get_logger
from app.integrations.data_sources import (
    CollectorError,
    IntegrationDisabledError,
    RateLimitCollectorError,
    get_collector,
)
from app.integrations.data_sources.base import CollectedItem
from app.modules.raw_data.models import (
    CollectionError,
    CollectionJob,
    RawItem,
    RawItemVersion,
    SourceMetric,
)
from app.modules.sources.models import IntegrationSyncLog, Source
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)


class CollectionService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def trigger(
        self,
        source: Source,
        *,
        actor_id: uuid.UUID | None,
        trigger: str = "manual",
        sync: bool = False,
    ) -> CollectionJob:
        bucket = int(datetime.now(UTC).timestamp()) // 900
        key = f"manual:{uuid.uuid4().hex}" if trigger == "manual" else f"{source.id}:{source.source_type}:{bucket}"
        existing = (
            await self.db.execute(
                select(CollectionJob).where(
                    CollectionJob.workspace_id == source.workspace_id,
                    CollectionJob.idempotency_key == key,
                    CollectionJob.status.in_(["pending", "running"]),
                )
            )
        ).scalar_one_or_none()
        if existing is not None:
            return existing
        job = CollectionJob(
            workspace_id=source.workspace_id,
            source_id=source.id,
            status="pending",
            trigger=trigger,
            idempotency_key=key,
            meta={"requested_by": str(actor_id) if actor_id else None, "source_type": source.source_type},
        )
        self.db.add(job)
        await self.db.commit()
        await self.db.refresh(job)
        if sync:
            return await self.run(job.id)
        self._enqueue(job.id)
        return job

    def _enqueue(self, job_id: uuid.UUID) -> None:
        try:
            from app.workers.tasks.collection import collect_source_task

            result = collect_source_task.delay(str(job_id))
            logger.info("collection_job_enqueued", extra={"event": "collection_job_enqueued", "task_id": result.id})
        except Exception as exc:  # broker unavailable in local dev
            logger.warning("collection_enqueue_failed", extra={"event": "collection_enqueue_failed"}, exc_info=exc)

    async def run(self, job_id: uuid.UUID) -> CollectionJob:
        job = await self.db.get(CollectionJob, job_id)
        if job is None:
            raise CollectorError("Collection job not found")
        if job.status == "running":
            return job
        if job.status in {"success", "partial"}:
            return job
        source = await self.db.get(Source, job.source_id) if job.source_id else None
        if source is None or not source.is_enabled:
            job.status = "failed"
            job.error_message = "Source is missing or disabled"
            job.finished_at = datetime.now(UTC)
            await self.db.commit()
            return job
        return await self.collect(source, job=job)

    async def collect(self, source: Source, *, job: CollectionJob | None = None) -> CollectionJob:
        job = job or CollectionJob(
            workspace_id=source.workspace_id,
            source_id=source.id,
            status="pending",
            trigger="manual",
            idempotency_key=f"inline:{uuid.uuid4().hex}",
        )
        if job.id is None:
            self.db.add(job)
            await self.db.flush()
        job.status = "running"
        job.started_at = datetime.now(UTC)
        await self.db.flush()
        sync_log = IntegrationSyncLog(
            workspace_id=source.workspace_id,
            source_id=source.id,
            status="running",
            started_at=job.started_at,
        )
        self.db.add(sync_log)
        await self.db.flush()

        try:
            collector = get_collector(source.source_type)
            items = await collector.collect(source_id=str(source.id), config=source.config or {}, url=source.url)
        except RateLimitCollectorError as exc:
            await self._fail(job, sync_log, source, exc, retryable=True)
            source.rate_limit_info = {
                "limited_at": datetime.now(UTC).isoformat(),
                "retry_after_seconds": exc.retry_after_seconds,
            }
            job.next_run_hint = datetime.now(UTC) + timedelta(seconds=exc.retry_after_seconds)  # type: ignore[attr-defined]
            await self.db.commit()
            return job
        except IntegrationDisabledError as exc:
            await self._fail(job, sync_log, source, exc, retryable=False)
            await self.db.commit()
            return job
        except Exception as exc:  # noqa: BLE001
            logger.exception("collection_failed", extra={"event": "collection_failed"}, exc_info=exc)
            await self._fail(job, sync_log, source, exc, retryable=getattr(exc, "retryable", True))
            await self.db.commit()
            return job

        created = updated = skipped = duplicates = 0
        for item in items:
            try:
                result, versioned = await self._persist_item(source, job, item)
            except (ValueError, IntegrityError) as exc:
                logger.warning("collection_item_rejected", extra={"event": "collection_item_rejected"}, exc_info=exc)
                skipped += 1
                continue
            if result is None:
                skipped += 1
            elif versioned:
                updated += 1
            else:
                created += 1
                if result.is_duplicate:
                    duplicates += 1
        job.items_found = len(items)
        job.items_created = created
        job.items_updated = updated
        job.items_skipped = skipped
        job.status = "success" if skipped == 0 else "partial"
        job.finished_at = datetime.now(UTC)
        job.meta = {**(job.meta or {}), "duplicates": duplicates}
        sync_log.status = "success" if skipped == 0 else "partial"
        sync_log.finished_at = job.finished_at
        sync_log.items_fetched = len(items)
        sync_log.items_created = created
        sync_log.items_updated = updated
        sync_log.items_skipped = skipped
        source.last_sync_at = job.finished_at
        source.last_success_at = job.finished_at
        source.last_error = None
        source.status = "active"
        self.db.add(
            SourceMetric(
                workspace_id=source.workspace_id,
                source_id=source.id,
                metric_name="items_collected",
                value=float(created + updated),
                recorded_at=job.finished_at,
                meta={"job_id": str(job.id)},
            )
        )
        await self.db.commit()
        self._dispatch_trend_analysis(source.workspace_id)
        return job

    async def _persist_item(
        self, source: Source, job: CollectionJob, item: CollectedItem
    ) -> tuple[RawItem | None, bool]:
        item.normalize()
        if not item.external_id or not item.title:
            raise ValueError("Collected item is missing external_id or title")
        existing = (
            await self.db.execute(
                select(RawItem).where(RawItem.source_id == source.id, RawItem.external_id == item.external_id)
            )
        ).scalar_one_or_none()
        now = datetime.now(UTC)
        if existing is not None:
            if existing.content_hash == item.content_hash and existing.title == item.title:
                return None, False
            existing.title = item.title
            existing.content = item.content
            existing.summary = item.summary
            existing.url = item.url or existing.url
            existing.canonical_url = item.url or existing.canonical_url
            existing.author = item.author or existing.author
            existing.published_at = item.published_at or existing.published_at
            existing.engagement = item.engagement
            existing.meta = {**existing.meta, **item.metadata}
            existing.content_hash = item.content_hash
            existing.word_count = len((item.content or "").split())
            self.db.add(
                RawItemVersion(
                    raw_item_id=existing.id,
                    title=item.title,
                    content=item.content,
                    content_hash=item.content_hash,
                    captured_at=now,
                )
            )
            await self.db.flush()
            return existing, True

        duplicate_of = (
            (
                await self.db.execute(
                    select(RawItem)
                    .where(
                        RawItem.workspace_id == source.workspace_id,
                        RawItem.dedup_key == item.dedup_key,
                        RawItem.is_duplicate.is_(False),
                    )
                    .limit(1)
                )
            )
            .scalars()
            .first()
        )
        raw_item = RawItem(
            workspace_id=source.workspace_id,
            source_id=source.id,
            collection_job_id=job.id,
            external_id=item.external_id,
            title=item.title,
            content=item.content,
            summary=item.summary,
            url=item.url,
            canonical_url=item.url,
            author=item.author,
            published_at=item.published_at or now,
            collected_at=item.collected_at,
            engagement=item.engagement,
            meta=item.metadata,
            content_hash=item.content_hash,
            dedup_key=item.dedup_key,
            is_duplicate=duplicate_of is not None,
            duplicate_of_id=duplicate_of.id if duplicate_of else None,
            word_count=len((item.content or "").split()),
        )
        self.db.add(raw_item)
        await self.db.flush()
        self.db.add(
            RawItemVersion(
                raw_item_id=raw_item.id,
                title=raw_item.title,
                content=raw_item.content,
                content_hash=raw_item.content_hash,
                captured_at=now,
            )
        )
        return raw_item, False

    async def _fail(
        self, job: CollectionJob, sync_log: IntegrationSyncLog, source: Source, exc: Exception, *, retryable: bool
    ) -> None:
        now = datetime.now(UTC)
        job.status = "failed"
        job.error_message = str(exc)[:2000]
        job.finished_at = now
        sync_log.status = "failed"
        sync_log.finished_at = now
        sync_log.error_message = str(exc)[:2000]
        source.last_sync_at = now
        source.last_error = str(exc)[:2000]
        source.status = "error"
        self.db.add(
            CollectionError(
                workspace_id=source.workspace_id,
                collection_job_id=job.id,
                source_id=source.id,
                error_type=getattr(exc, "error_type", type(exc).__name__),
                message=str(exc)[:4000],
                retryable=retryable,
                occurred_at=now,
            )
        )

    def _dispatch_trend_analysis(self, workspace_id: uuid.UUID) -> None:
        try:
            from app.workers.tasks.trend_analysis import analyze_workspace_task

            analyze_workspace_task.delay(str(workspace_id))
        except Exception as exc:  # worker may be offline in development
            logger.info(
                "trend_analysis_dispatch_skipped", extra={"event": "trend_analysis_dispatch_skipped"}, exc_info=exc
            )
