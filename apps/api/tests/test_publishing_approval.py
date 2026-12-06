from __future__ import annotations

import uuid

import pytest
from app.core.bootstrap import provision_workspace
from app.core.exceptions import ConflictError, ForbiddenError
from app.core.security import encrypt_secret, hash_password
from app.integrations.social import SocialAmbiguousError
from app.integrations.social.base import PublishResult
from app.modules.approvals.service import ApprovalService
from app.modules.content.models import ContentPost, ContentVersion
from app.modules.publishing.models import PublishingAttempt, PublishingJob
from app.modules.publishing.schemas import PublishRequest
from app.modules.publishing.service import PublishingService
from app.modules.social_accounts.models import IntegrationCredential, SocialAccount
from app.modules.users.models import User
from app.shared.utils.normalization import content_hash
from sqlalchemy import func, select


async def _workspace_with_approved_content(session_factory):
    async with session_factory() as session:
        user = User(
            email=f"editor-{uuid.uuid4().hex[:8]}@example.com",
            hashed_password=hash_password("SuperSecret123"),
            full_name="Editor",
            is_verified=True,
        )
        session.add(user)
        await session.flush()
        workspace = await provision_workspace(session, owner=user, name="Publishing Test", commit=False)
        post = ContentPost(
            workspace_id=workspace.id,
            title="Why AI agents need guardrails",
            body="A practical argument for approval gates before autonomous publishing.",
            hook="AI agents are moving fast.",
            conclusion="Guardrails are a product feature, not a compliance afterthought.",
            hashtags=["#AI", "#ContentOps"],
            status="draft",
            created_by_id=user.id,
        )
        session.add(post)
        await session.flush()
        version = ContentVersion(
            content_post_id=post.id,
            workspace_id=workspace.id,
            version=1,
            title=post.title,
            body=post.body,
            hook=post.hook,
            conclusion=post.conclusion,
            hashtags=post.hashtags,
            content_hash=content_hash(post.title, post.body),
            created_by_id=user.id,
        )
        session.add(version)
        await session.flush()
        post.current_version_id = version.id
        account = SocialAccount(
            workspace_id=workspace.id,
            platform="linkedin",
            external_account_id=f"member-{uuid.uuid4().hex[:8]}",
            display_name="Test Member",
            status="connected",
            meta={"author_urn": "urn:li:person:test"},
        )
        session.add(account)
        await session.flush()
        session.add(
            IntegrationCredential(
                workspace_id=workspace.id,
                social_account_id=account.id,
                credential_type="oauth_access_token",
                credential_key="default",
                encrypted_value=encrypt_secret("test-access-token"),
            )
        )
        await session.commit()
        return {
            "user_id": user.id,
            "workspace_id": workspace.id,
            "post_id": post.id,
            "version_id": version.id,
            "account_id": account.id,
        }


async def _approve(session_factory, ids):
    async with session_factory() as session:
        post = await session.get(ContentPost, ids["post_id"])
        version = await session.get(ContentVersion, ids["version_id"])
        approval = await ApprovalService(session).request_approval(
            post=post,
            version=version,
            requested_by_id=ids["user_id"],
            approver_id=None,
            note="Please review",
        )
        await session.commit()
        await ApprovalService(session).decide(
            ids["workspace_id"], approval.id, ids["user_id"], action="approve", comment="Ship it"
        )
        await session.commit()


@pytest.mark.asyncio
async def test_approval_is_bound_to_exact_content_version(seeded, session_factory):
    ids = await _workspace_with_approved_content(session_factory)
    async with session_factory() as session:
        post = await session.get(ContentPost, ids["post_id"])
        approval = await ApprovalService(session).request_approval(
            post=post,
            version=await session.get(ContentVersion, ids["version_id"]),
            requested_by_id=ids["user_id"],
            approver_id=None,
            note=None,
        )
        await session.commit()

        # Editing content creates a new version; the pending approval is now stale.
        version2 = ContentVersion(
            content_post_id=post.id,
            workspace_id=ids["workspace_id"],
            version=2,
            title="Edited title",
            body="Edited body",
            hashtags=[],
            content_hash=content_hash("Edited title", "Edited body"),
            created_by_id=ids["user_id"],
        )
        session.add(version2)
        await session.flush()
        post.current_version_id = version2.id
        await session.commit()

        with pytest.raises(ConflictError) as exc:
            await ApprovalService(session).decide(
                ids["workspace_id"], approval.id, ids["user_id"], action="approve", comment=None
            )
        assert exc.value.code == "stale_approval"


@pytest.mark.asyncio
async def test_publishing_rejects_when_approved_version_is_not_current(seeded, session_factory):
    ids = await _workspace_with_approved_content(session_factory)
    await _approve(session_factory, ids)
    async with session_factory() as session:
        post = await session.get(ContentPost, ids["post_id"])
        version2 = ContentVersion(
            content_post_id=post.id,
            workspace_id=ids["workspace_id"],
            version=2,
            title="Changed after approval",
            body="Changed body",
            hashtags=[],
            content_hash=content_hash("Changed after approval"),
            created_by_id=ids["user_id"],
        )
        session.add(version2)
        await session.flush()
        post.current_version_id = version2.id
        await session.commit()

        with pytest.raises(ForbiddenError) as exc:
            await PublishingService(session).publish_now(
                ids["workspace_id"],
                ids["user_id"],
                PublishRequest(content_id=post.id, social_account_id=ids["account_id"], confirm=True),
            )
        assert exc.value.code == "approval_required"


@pytest.mark.asyncio
async def test_publish_now_is_idempotent(seeded, session_factory):
    ids = await _workspace_with_approved_content(session_factory)
    await _approve(session_factory, ids)
    async with session_factory() as session:
        service = PublishingService(session)
        payload = PublishRequest(
            content_id=ids["post_id"],
            social_account_id=ids["account_id"],
            idempotency_key="fixed-key-1",
            confirm=True,
        )
        first = await service.publish_now(ids["workspace_id"], ids["user_id"], payload)
        second = await service.publish_now(ids["workspace_id"], ids["user_id"], payload)
        assert first.id == second.id
        count = (
            await session.execute(
                select(func.count()).select_from(PublishingJob).where(PublishingJob.workspace_id == ids["workspace_id"])
            )
        ).scalar_one()
        assert count == 1


class _SuccessPublisher:
    async def publish_text(self, **kwargs) -> PublishResult:
        return PublishResult(
            external_post_id="urn:li:share:sync-1",
            post_url="https://www.linkedin.com/feed/update/urn:li:share:sync-1/",
            request_id="req-sync",
        )

    async def publish_image(self, **kwargs) -> PublishResult:
        return await self.publish_text(**kwargs)


@pytest.mark.asyncio
async def test_sync_publish_records_published_post(seeded, session_factory, monkeypatch):
    ids = await _workspace_with_approved_content(session_factory)
    await _approve(session_factory, ids)
    monkeypatch.setattr("app.modules.publishing.service.get_publisher", lambda platform: _SuccessPublisher())

    async with session_factory() as session:
        job = await PublishingService(session).publish_now(
            ids["workspace_id"],
            ids["user_id"],
            PublishRequest(content_id=ids["post_id"], social_account_id=ids["account_id"], confirm=True),
            sync=True,
        )
        assert job.status == "published", job.last_error

        published = await PublishingService(session).repo.published_for_job(job.id)
        assert published is not None
        assert published.external_post_id == "urn:li:share:sync-1"
        assert published.post_url == "https://www.linkedin.com/feed/update/urn:li:share:sync-1/"


class _AmbiguousPublisher:
    async def publish_text(self, **kwargs) -> PublishResult:
        raise SocialAmbiguousError("LinkedIn timed out after accepting the request", request_id="req-ambiguous")

    async def publish_image(self, **kwargs) -> PublishResult:
        raise SocialAmbiguousError("LinkedIn timed out after accepting the request", request_id="req-ambiguous")


@pytest.mark.asyncio
async def test_ambiguous_publish_requires_manual_reconciliation(seeded, session_factory, monkeypatch):
    ids = await _workspace_with_approved_content(session_factory)
    await _approve(session_factory, ids)
    async with session_factory() as session:
        job = await PublishingService(session).publish_now(
            ids["workspace_id"],
            ids["user_id"],
            PublishRequest(content_id=ids["post_id"], social_account_id=ids["account_id"], confirm=True),
        )
        job_id = job.id

    monkeypatch.setattr("app.modules.publishing.service.get_publisher", lambda platform: _AmbiguousPublisher())

    async with session_factory() as session:
        result = await PublishingService(session).execute(job_id)
        assert result.status == "needs_reconciliation", result.last_error

        # A second execution must not create another attempt or retry blindly.
        again = await PublishingService(session).execute(job_id)
        assert again.status == "needs_reconciliation"
        attempts = (
            await session.execute(
                select(func.count()).select_from(PublishingAttempt).where(PublishingAttempt.publishing_job_id == job_id)
            )
        ).scalar_one()
        assert attempts == 1
