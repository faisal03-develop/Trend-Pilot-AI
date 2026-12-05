"""Publishing orchestration with approval binding and safe idempotency."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from app.core.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.core.logging import get_logger
from app.integrations.social import (
    SocialAmbiguousError,
    SocialAuthError,
    SocialIntegrationError,
    SocialRateLimitError,
    SocialTransientError,
    get_publisher,
)
from app.modules.approvals.service import ApprovalService
from app.modules.content.models import ContentPost, ContentVersion
from app.modules.media.models import MediaAsset
from app.modules.notifications.service import NotificationService
from app.modules.publishing.idempotency import default_key
from app.modules.publishing.models import (
    PublishedPost,
    PublishingAttempt,
    PublishingError,
    PublishingJob,
    ScheduledPost,
)
from app.modules.publishing.repository import PublishingRepository
from app.modules.publishing.schemas import PublishRequest, ReconcileRequest, ScheduleRequest
from app.modules.social_accounts.service import SocialAccountService
from app.modules.usage_limits.service import UsageLimitService
from app.shared.enums.status import ContentStatus, NotificationType
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)

MAX_TEXT_LENGTH = 2900


def compose_text(version: ContentVersion, post: ContentPost) -> str:
    parts = [version.hook, version.body, version.conclusion, version.call_to_action]
    text = "\n\n".join(part.strip() for part in parts if part and part.strip())
    hashtags = " ".join(tag for tag in (version.hashtags or []) if tag)
    sources = [source["url"] for source in (post.sources or []) if isinstance(source, dict) and source.get("url")]
    if hashtags:
        text = f"{text}\n\n{hashtags}"
    # Include at most two source links so the post stays readable.
    if sources:
        text = f"{text}\n\nSources:\n" + "\n".join(dict.fromkeys(sources[:2]))
    return text.strip()[:MAX_TEXT_LENGTH]


class PublishingService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = PublishingRepository(db)

    async def _load_post_version(
        self, workspace_id: uuid.UUID, content_id: uuid.UUID
    ) -> tuple[ContentPost, ContentVersion]:
        post = (
            await self.db.execute(
                select(ContentPost).where(ContentPost.id == content_id, ContentPost.workspace_id == workspace_id)
            )
        ).scalar_one_or_none()
        if post is None:
            raise NotFoundError("Content not found", code="content_not_found")
        if post.current_version_id is None:
            raise BadRequestError("Content has no version", code="missing_version")
        version = await self.db.get(ContentVersion, post.current_version_id)
        if version is None:
            raise BadRequestError("Current content version is missing", code="missing_version")
        return post, version

    async def _assert_approved(self, post: ContentPost, version: ContentVersion) -> None:
        if post.approved_version_id != version.id or post.status != ContentStatus.APPROVED:
            raise ForbiddenError(
                "Publishing requires the current content version to be approved",
                code="approval_required",
            )
        await ApprovalService(self.db).assert_current_approval(post.id, version.id)

    async def _load_approved(
        self, workspace_id: uuid.UUID, content_id: uuid.UUID
    ) -> tuple[ContentPost, ContentVersion]:
        post, version = await self._load_post_version(workspace_id, content_id)
        await self._assert_approved(post, version)
        return post, version

    async def publish_now(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, payload: PublishRequest, *, sync: bool = False
    ) -> PublishingJob:
        if not payload.confirm:
            raise BadRequestError("Publishing requires explicit confirmation", code="confirmation_required")
        # Resolve the job key before approval checks so a repeated idempotent
        # request returns the original job even after it transitioned to
        # "publishing" or "published".
        post, version = await self._load_post_version(workspace_id, payload.content_id)
        account = await SocialAccountService(self.db).get(workspace_id, payload.social_account_id)
        if account.status != "connected":
            raise ConflictError("Social account is not connected", code="account_not_connected")
        key = default_key(
            content_id=post.id,
            version_id=version.id,
            account_id=account.id,
            explicit=payload.idempotency_key,
        )
        existing = await self.repo.job_by_key(workspace_id, key)
        if existing is not None:
            return existing
        await self._assert_approved(post, version)
        await UsageLimitService(self.db).check_and_record(
            workspace_id=workspace_id,
            user_id=user_id,
            metric="publishings",
            source="publish_request",
            related_entity_type="content_post",
            related_entity_id=post.id,
            enforce=True,
        )
        job = PublishingJob(
            workspace_id=workspace_id,
            content_post_id=post.id,
            content_version_id=version.id,
            social_account_id=account.id,
            status="queued",
            idempotency_key=key,
            meta={
                "requested_by": str(user_id),
                "text_preview": compose_text(version, post)[:500],
            },
        )
        self.db.add(job)
        post.status = str(ContentStatus.PUBLISHING)
        await self.db.commit()
        await self.db.refresh(job)
        if sync:
            return await self.execute(job.id)
        self.enqueue(job.id)
        return job

    def enqueue(self, job_id: uuid.UUID) -> None:
        try:
            from app.workers.tasks.publishing import publish_post_task

            result = publish_post_task.delay(str(job_id))
            logger.info("publishing_job_enqueued", extra={"event": "publishing_job_enqueued", "task_id": result.id})
        except Exception as exc:  # broker may be offline in development
            logger.warning("publishing_enqueue_failed", extra={"event": "publishing_enqueue_failed"}, exc_info=exc)

    async def execute(self, job_id: uuid.UUID) -> PublishingJob:
        job = await self.repo.get_job_for_update(job_id)
        if job is None:
            raise NotFoundError("Publishing job not found", code="publishing_job_not_found")
        if job.status in {"published", "needs_reconciliation", "cancelled"}:
            await self.db.commit()
            return job
        if job.attempt_count >= job.max_attempts:
            job.status = "failed"
            await self.db.commit()
            return job

        post = await self.db.get(ContentPost, job.content_post_id)
        version = await self.db.get(ContentVersion, job.content_version_id)
        account = await SocialAccountService(self.db).get(job.workspace_id, job.social_account_id)
        if post is None or version is None:
            return await self._fail_terminal(job, "Content or version no longer exists", "missing_content")
        # Re-check approval bound to the exact version at execution time.
        try:
            if post.approved_version_id != version.id:
                raise ForbiddenError(
                    "The approved version no longer matches the scheduled content version",
                    code="approval_version_mismatch",
                )
            await ApprovalService(self.db).assert_current_approval(post.id, version.id)
        except ForbiddenError as exc:
            return await self._fail_terminal(job, str(exc), exc.code)
        if account.status != "connected":
            return await self._fail_terminal(job, "Social account is not connected", "account_not_connected")

        try:
            publisher = get_publisher(account.platform)
        except SocialIntegrationError as exc:
            return await self._fail_terminal(job, str(exc), "unsupported_platform")
        text = compose_text(version, post)
        if not text:
            return await self._fail_terminal(job, "Content is empty", "empty_content")
        max_text_length = getattr(publisher, "max_text_length", None)
        if max_text_length:
            text = text[:max_text_length].rstrip()
        image = await self._content_image(post.id)
        if image is None and getattr(publisher, "requires_image", False):
            return await self._fail_terminal(
                job,
                f"{account.platform.title()} publishing requires a JPEG image attached to the content",
                "image_required",
            )
        attempt_number = await self.repo.next_attempt_number(job.id)
        attempt = PublishingAttempt(
            publishing_job_id=job.id,
            attempt_number=attempt_number,
            status="running",
            started_at=datetime.now(UTC),
        )
        self.db.add(attempt)
        job.status = "publishing"
        job.attempt_count = attempt_number
        job.started_at = job.started_at or datetime.now(UTC)
        await self.db.flush()
        await self.db.commit()

        try:
            token = await SocialAccountService(self.db).access_token(account)
            author_urn = (account.meta or {}).get("author_urn")
            if not author_urn:
                author_urn = (
                    account.external_account_id
                    if account.platform == "instagram"
                    else f"urn:li:person:{account.external_account_id}"
                )
            if image is not None:
                asset, image_bytes = image
                if getattr(publisher, "requires_public_media_url", False):
                    image_url = await self._prepare_instagram_image_url(asset, image_bytes)
                    result = await publisher.publish_image_url(
                        access_token=token,
                        author_urn=author_urn,
                        text=text,
                        image_url=image_url,
                        idempotency_key=job.idempotency_key,
                    )
                else:
                    result = await publisher.publish_image(
                        access_token=token,
                        author_urn=author_urn,
                        text=text,
                        image_bytes=image_bytes,
                        idempotency_key=job.idempotency_key,
                    )
            else:
                result = await publisher.publish_text(
                    access_token=token,
                    author_urn=author_urn,
                    text=text,
                    idempotency_key=job.idempotency_key,
                )
        except SocialAmbiguousError as exc:
            return await self._ambiguous(job, attempt, str(exc), getattr(exc, "request_id", None))
        except SocialRateLimitError as exc:
            return await self._retry(job, attempt, str(exc), "rate_limited", exc.retry_after_seconds)
        except SocialTransientError as exc:
            return await self._retry(job, attempt, str(exc), "transient_error", 120)
        except SocialAuthError as exc:
            account.status = "error"
            account.last_error = str(exc)[:1000]
            return await self._fail_terminal(job, str(exc), "auth_error")
        except SocialIntegrationError as exc:
            return await self._fail_terminal(job, str(exc), getattr(exc, "error_type", "publish_rejected"))
        except Exception as exc:  # noqa: BLE001
            logger.exception("publish_unexpected_error", extra={"event": "publish_unexpected_error"})
            return await self._ambiguous(job, attempt, f"Unexpected publish error: {exc}", None)

        now = datetime.now(UTC)
        published = PublishedPost(
            workspace_id=job.workspace_id,
            content_post_id=job.content_post_id,
            social_account_id=job.social_account_id,
            scheduled_post_id=job.scheduled_post_id,
            publishing_job_id=job.id,
            external_post_id=result.external_post_id,
            post_url=result.post_url,
            published_at=now,
            status="published",
            meta={"request_id": result.request_id, **result.meta},
        )
        self.db.add(published)
        attempt.status = "success"
        attempt.external_post_id = result.external_post_id
        attempt.finished_at = now
        job.status = "published"
        job.finished_at = now
        job.last_error = None
        post.status = str(ContentStatus.PUBLISHED)
        post.published_at = now
        if job.scheduled_post_id:
            scheduled = await self.db.get(ScheduledPost, job.scheduled_post_id)
            if scheduled is not None:
                scheduled.status = "published"
        await UsageLimitService(self.db).check_and_record(
            workspace_id=job.workspace_id,
            metric="publishings",
            source="publish_success",
            related_entity_type="published_post",
            related_entity_id=published.id,
            enforce=False,
        )
        notifications = NotificationService(self.db)
        target_user_id = post.created_by_id
        if target_user_id is None and (job.meta or {}).get("requested_by"):
            try:
                target_user_id = uuid.UUID(str(job.meta["requested_by"]))
            except ValueError:
                target_user_id = None
        notification_title = f"Published: {post.title}"
        notification_body = f"Your content was published to {account.platform.title()}."
        notification_link = result.post_url or f"/content-studio/{post.id}"
        notification_data = {
            "published_post_id": str(published.id),
            "external_post_id": result.external_post_id,
        }
        if target_user_id is not None:
            await notifications.notify(
                workspace_id=job.workspace_id,
                user_id=target_user_id,
                type_=str(NotificationType.PUBLISHING_SUCCESS),
                title=notification_title,
                body=notification_body,
                link=notification_link,
                data=notification_data,
            )
        else:
            await notifications.notify_roles(
                workspace_id=job.workspace_id,
                roles=["owner", "admin", "editor"],
                type_=str(NotificationType.PUBLISHING_SUCCESS),
                title=notification_title,
                body=notification_body,
                link=notification_link,
                data=notification_data,
            )
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def _content_image(self, content_id: uuid.UUID) -> tuple[MediaAsset, bytes] | None:
        asset = (
            (
                await self.db.execute(
                    select(MediaAsset)
                    .where(
                        MediaAsset.content_post_id == content_id,
                        MediaAsset.status == "ready",
                        MediaAsset.media_type == "image",
                    )
                    .order_by(MediaAsset.created_at.desc())
                )
            )
            .scalars()
            .first()
        )
        if asset is None:
            return None
        from app.integrations.storage import get_storage

        try:
            data = await get_storage().get(asset.storage_key)
        except Exception as exc:  # noqa: BLE001
            logger.warning("publish_media_load_failed", extra={"event": "publish_media_load_failed"}, exc_info=exc)
            return None
        return asset, data

    async def _prepare_instagram_image_url(self, asset: MediaAsset, image_bytes: bytes) -> str:
        """Convert the attached image to JPEG and return a public HTTPS URL."""

        from app.integrations.social.media import to_instagram_jpeg, validate_public_media_url
        from app.integrations.storage import get_storage

        storage = get_storage()
        jpeg = to_instagram_jpeg(image_bytes)
        key = f"instagram/{asset.workspace_id}/{asset.id}.jpg"
        stored = await storage.put(key, jpeg, "image/jpeg")
        url = stored.url or storage.public_url(key)
        if not url:
            raise SocialIntegrationError(
                "Instagram requires a public image URL, but storage did not return one. Configure S3 or "
                "STORAGE_PUBLIC_BASE_URL."
            )
        return validate_public_media_url(url)

    async def _retry(
        self, job: PublishingJob, attempt: PublishingAttempt, message: str, error_type: str, delay_seconds: int
    ) -> PublishingJob:
        now = datetime.now(UTC)
        attempt.status = "failed"
        attempt.finished_at = now
        attempt.error_message = message[:2000]
        self.db.add(
            PublishingError(
                publishing_job_id=job.id,
                attempt_id=attempt.id,
                error_type=error_type,
                message=message[:4000],
                retryable=True,
                occurred_at=now,
            )
        )
        if job.attempt_count >= job.max_attempts:
            job.status = "failed"
            job.finished_at = now
            await self._mark_content_failed(job)
        else:
            job.status = "queued"
            job.next_attempt_at = now + timedelta(seconds=delay_seconds)
        job.last_error = message[:2000]
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def _ambiguous(
        self, job: PublishingJob, attempt: PublishingAttempt, message: str, request_id: str | None
    ) -> PublishingJob:
        now = datetime.now(UTC)
        attempt.status = "ambiguous"
        attempt.is_ambiguous = True
        attempt.request_id = request_id
        attempt.finished_at = now
        attempt.error_message = message[:2000]
        job.status = "needs_reconciliation"
        job.last_error = message[:2000]
        job.finished_at = now
        self.db.add(
            PublishingError(
                publishing_job_id=job.id,
                attempt_id=attempt.id,
                error_type="ambiguous_publish_result",
                message=(message + " Verify the platform before any retry.")[:4000],
                retryable=False,
                occurred_at=now,
            )
        )
        await NotificationService(self.db).notify_roles(
            workspace_id=job.workspace_id,
            roles=["owner", "admin", "editor"],
            type_=str(NotificationType.PUBLISHING_FAILED),
            title="Publishing needs manual reconciliation",
            body=(
                "The social platform did not confirm the publish result. "
                "Check the platform before retrying to avoid duplicates."
            ),
            link=f"/publishing?job={job.id}",
            data={"job_id": str(job.id), "requires_reconciliation": True},
        )
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def _fail_terminal(self, job: PublishingJob, message: str, error_type: str) -> PublishingJob:
        job.status = "failed"
        job.last_error = message[:2000]
        job.finished_at = datetime.now(UTC)
        self.db.add(
            PublishingError(
                publishing_job_id=job.id,
                error_type=error_type,
                message=message[:4000],
                retryable=False,
                occurred_at=datetime.now(UTC),
            )
        )
        await self._mark_content_failed(job)
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def _mark_content_failed(self, job: PublishingJob) -> None:
        post = await self.db.get(ContentPost, job.content_post_id)
        if post is not None and post.status == ContentStatus.PUBLISHING:
            post.status = str(ContentStatus.APPROVED)
        if job.scheduled_post_id:
            scheduled = await self.db.get(ScheduledPost, job.scheduled_post_id)
            if scheduled is not None:
                scheduled.status = "failed"
                scheduled.last_error = job.last_error

    async def reconcile(
        self, workspace_id: uuid.UUID, job_id: uuid.UUID, user_id: uuid.UUID, payload: ReconcileRequest
    ) -> PublishingJob:
        job = await self.repo.get_job(workspace_id, job_id)
        if job is None:
            raise NotFoundError("Publishing job not found", code="publishing_job_not_found")
        if job.status != "needs_reconciliation":
            raise ConflictError("Only ambiguous jobs can be reconciled", code="job_not_reconcilable")
        if not payload.external_post_id:
            raise BadRequestError(
                "External post id is required to confirm a successful publish",
                code="external_post_id_required",
            )
        post = await self.db.get(ContentPost, job.content_post_id)
        now = datetime.now(UTC)
        published = PublishedPost(
            workspace_id=workspace_id,
            content_post_id=job.content_post_id,
            social_account_id=job.social_account_id,
            scheduled_post_id=job.scheduled_post_id,
            publishing_job_id=job.id,
            external_post_id=payload.external_post_id,
            post_url=payload.post_url,
            published_at=now,
            status="published",
            meta={"reconciled_by": str(user_id), "note": payload.note},
        )
        self.db.add(published)
        job.status = "published"
        job.finished_at = now
        job.last_error = None
        if post is not None:
            post.status = str(ContentStatus.PUBLISHED)
            post.published_at = now
        if job.scheduled_post_id:
            scheduled = await self.db.get(ScheduledPost, job.scheduled_post_id)
            if scheduled is not None:
                scheduled.status = "published"
                scheduled.published_post_id = published.id
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def cancel(self, workspace_id: uuid.UUID, job_id: uuid.UUID) -> PublishingJob:
        job = await self.repo.get_job(workspace_id, job_id)
        if job is None:
            raise NotFoundError("Publishing job not found", code="publishing_job_not_found")
        if job.status in {"publishing", "published", "needs_reconciliation"}:
            raise ConflictError("This job can no longer be cancelled", code="job_not_cancellable")
        job.status = "cancelled"
        await self._mark_content_failed(job)
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def schedule(self, workspace_id: uuid.UUID, user_id: uuid.UUID, payload: ScheduleRequest) -> ScheduledPost:
        post, version = await self._load_approved(workspace_id, payload.content_id)
        account = await SocialAccountService(self.db).get(workspace_id, payload.social_account_id)
        if account.status != "connected":
            raise ConflictError("Social account is not connected", code="account_not_connected")
        if payload.scheduled_for.tzinfo is None:
            raise BadRequestError("scheduled_for must include a timezone", code="timezone_required")
        if payload.scheduled_for <= datetime.now(UTC):
            raise BadRequestError("scheduled_for must be in the future", code="invalid_schedule_time")
        key = default_key(
            content_id=post.id,
            version_id=version.id,
            account_id=account.id,
            explicit=payload.idempotency_key or f"sched:{uuid.uuid4().hex}",
        )
        existing = await self.repo.scheduled_by_key(workspace_id, key)
        if existing is not None:
            return existing
        scheduled = ScheduledPost(
            workspace_id=workspace_id,
            content_post_id=post.id,
            content_version_id=version.id,
            social_account_id=account.id,
            scheduled_for=payload.scheduled_for.astimezone(UTC),
            timezone=payload.timezone,
            status="scheduled",
            idempotency_key=key,
            created_by_id=user_id,
        )
        self.db.add(scheduled)
        post.scheduled_at = payload.scheduled_for.astimezone(UTC)
        await self.db.commit()
        await self.db.refresh(scheduled)
        return scheduled

    async def reschedule(self, workspace_id: uuid.UUID, scheduled_id: uuid.UUID, scheduled_for) -> ScheduledPost:
        scheduled = await self.repo.get_scheduled(workspace_id, scheduled_id)
        if scheduled is None:
            raise NotFoundError("Scheduled post not found", code="scheduled_post_not_found")
        if scheduled.status not in {"scheduled", "failed"}:
            raise ConflictError("This post cannot be rescheduled", code="not_reschedulable")
        if scheduled_for.tzinfo is None:
            raise BadRequestError("scheduled_for must include a timezone", code="timezone_required")
        scheduled.scheduled_for = scheduled_for.astimezone(UTC)
        scheduled.status = "scheduled"
        scheduled.last_error = None
        await self.db.commit()
        await self.db.refresh(scheduled)
        return scheduled

    async def cancel_scheduled(self, workspace_id: uuid.UUID, scheduled_id: uuid.UUID) -> ScheduledPost:
        scheduled = await self.repo.get_scheduled(workspace_id, scheduled_id)
        if scheduled is None:
            raise NotFoundError("Scheduled post not found", code="scheduled_post_not_found")
        if scheduled.status in {"published", "publishing"}:
            raise ConflictError("This scheduled post can no longer be cancelled", code="not_cancellable")
        scheduled.status = "cancelled"
        await self.db.commit()
        await self.db.refresh(scheduled)
        return scheduled

    async def run_due(self) -> int:
        due = await self.repo.due_scheduled()
        launched = 0
        for scheduled in due:
            post = await self.db.get(ContentPost, scheduled.content_post_id)
            if post is None:
                scheduled.status = "failed"
                scheduled.last_error = "Content was deleted"
                continue
            if post.current_version_id != scheduled.content_version_id:
                scheduled.status = "failed"
                scheduled.last_error = "Content changed after scheduling; re-approve and reschedule"
                continue
            job = PublishingJob(
                workspace_id=scheduled.workspace_id,
                scheduled_post_id=scheduled.id,
                content_post_id=scheduled.content_post_id,
                content_version_id=scheduled.content_version_id,
                social_account_id=scheduled.social_account_id,
                status="queued",
                idempotency_key=f"scheduled:{scheduled.id}",
                meta={"scheduled_for": scheduled.scheduled_for.isoformat()},
            )
            self.db.add(job)
            scheduled.status = "publishing"
            await self.db.flush()
            launched += 1
            self.enqueue(job.id)
        await self.db.commit()
        return launched
