from __future__ import annotations

import uuid
from datetime import UTC, datetime

from app.core.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.core.logging import get_logger
from app.modules.approvals.models import Approval, ApprovalComment, ApprovalHistory
from app.modules.approvals.repository import ApprovalRepository
from app.modules.approvals.workflow import ensure_approval_is_current, status_for_action
from app.modules.content.models import ContentPost, ContentVersion
from app.modules.notifications.service import NotificationService
from app.modules.workspaces.models import WorkspaceMember
from app.shared.enums.status import NotificationType
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)


class ApprovalService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = ApprovalRepository(db)

    async def request_approval(
        self,
        *,
        post: ContentPost,
        version: ContentVersion,
        requested_by_id: uuid.UUID,
        approver_id: uuid.UUID | None,
        note: str | None,
    ) -> Approval:
        if approver_id is not None:
            membership = (
                await self.db.execute(
                    select(WorkspaceMember).where(
                        WorkspaceMember.workspace_id == post.workspace_id,
                        WorkspaceMember.user_id == approver_id,
                        WorkspaceMember.is_active.is_(True),
                    )
                )
            ).scalar_one_or_none()
            if membership is None:
                raise BadRequestError("Assigned approver is not an active workspace member", code="invalid_approver")
            if membership.role not in {"owner", "admin", "approver"}:
                raise BadRequestError("Assigned user does not have an approver role", code="invalid_approver_role")
        pending = await self.repo.pending_for_content(post.id)
        for existing in pending:
            existing.status = "cancelled"
            existing.invalidated_at = datetime.now(UTC)
            self.db.add(
                ApprovalHistory(
                    approval_id=existing.id,
                    action="cancelled",
                    actor_id=requested_by_id,
                    from_status="pending",
                    to_status="cancelled",
                    comment="Superseded by a new review request",
                )
            )
        approval = Approval(
            workspace_id=post.workspace_id,
            content_post_id=post.id,
            content_version_id=version.id,
            status="pending",
            requested_by_id=requested_by_id,
            assigned_to_id=approver_id,
            requested_at=datetime.now(UTC),
            content_hash=version.content_hash,
            decision_note=note,
        )
        self.db.add(approval)
        await self.db.flush()
        self.db.add(
            ApprovalHistory(
                approval_id=approval.id,
                action="submitted",
                actor_id=requested_by_id,
                from_status=None,
                to_status="pending",
                comment=note,
            )
        )
        notifications = NotificationService(self.db)
        title = f"Review requested: {post.title}"
        link = f"/approvals?approval={approval.id}"
        if approver_id:
            await notifications.notify(
                workspace_id=post.workspace_id,
                user_id=approver_id,
                type_=str(NotificationType.APPROVAL_REQUESTED),
                title=title,
                body="A content draft is waiting for your review.",
                link=link,
                data={"approval_id": str(approval.id), "content_id": str(post.id)},
            )
        else:
            await notifications.notify_roles(
                workspace_id=post.workspace_id,
                roles=["owner", "admin", "approver"],
                type_=str(NotificationType.APPROVAL_REQUESTED),
                title=title,
                body="A content draft is waiting for review.",
                link=link,
                data={"approval_id": str(approval.id), "content_id": str(post.id)},
                exclude_user_id=requested_by_id,
            )
        await self.db.flush()
        return approval

    async def list_items(self, workspace_id: uuid.UUID, status: str | None, page: int, page_size: int):
        return await self.repo.list_items(workspace_id, status, (page - 1) * page_size, page_size)

    async def get(self, workspace_id: uuid.UUID, approval_id: uuid.UUID) -> Approval:
        approval = await self.repo.get(workspace_id, approval_id)
        if approval is None:
            raise NotFoundError("Approval not found", code="approval_not_found")
        approval.history = await self.repo.history(approval.id)  # type: ignore[attr-defined]
        approval.comments = await self.repo.comments(approval.id)  # type: ignore[attr-defined]
        post = await self.db.get(ContentPost, approval.content_post_id)
        approval.content_title = post.title if post else None  # type: ignore[attr-defined]
        return approval

    async def decide(
        self,
        workspace_id: uuid.UUID,
        approval_id: uuid.UUID,
        actor_id: uuid.UUID,
        *,
        action: str,
        comment: str | None,
    ) -> Approval:
        approval = await self.repo.get(workspace_id, approval_id)
        if approval is None:
            raise NotFoundError("Approval not found", code="approval_not_found")
        post = await self.db.get(ContentPost, approval.content_post_id)
        version = await self.db.get(ContentVersion, approval.content_version_id)
        if post is None or version is None:
            raise ConflictError("Approval is linked to missing content", code="approval_content_missing")
        ensure_approval_is_current(approval, post, version)
        approval_status, content_status = status_for_action(action)
        previous = approval.status
        approval.status = approval_status
        approval.decided_by_id = actor_id
        approval.decided_at = datetime.now(UTC)
        if comment:
            approval.decision_note = comment
        post.status = content_status
        if action == "approve":
            post.approved_version_id = version.id
            version.is_approved = True
            other_pending = await self.repo.pending_for_content(post.id)
            for other in other_pending:
                if other.id == approval.id:
                    continue
                other.status = "cancelled"
                other.invalidated_at = datetime.now(UTC)
                self.db.add(
                    ApprovalHistory(
                        approval_id=other.id,
                        action="cancelled",
                        actor_id=actor_id,
                        from_status="pending",
                        to_status="cancelled",
                        comment="Another approval was completed",
                    )
                )
        else:
            post.approved_version_id = None
            version.is_approved = False
        self.db.add(
            ApprovalHistory(
                approval_id=approval.id,
                action=approval_status,
                actor_id=actor_id,
                from_status=previous,
                to_status=approval_status,
                comment=comment,
            )
        )
        if approval.requested_by_id and approval.requested_by_id != actor_id:
            await NotificationService(self.db).notify(
                workspace_id=workspace_id,
                user_id=approval.requested_by_id,
                type_=str(NotificationType.APPROVAL_RESULT),
                title=f"Review {approval_status.replace('_', ' ')}: {post.title}",
                body=comment or f"Your content was {approval_status.replace('_', ' ')}.",
                link=f"/content-studio/{post.id}",
                data={"approval_id": str(approval.id), "content_id": str(post.id), "result": approval_status},
            )
        await self.db.commit()
        await self.db.refresh(approval)
        return approval

    async def approve(
        self, workspace_id: uuid.UUID, approval_id: uuid.UUID, actor_id: uuid.UUID, comment: str | None
    ) -> Approval:
        return await self.decide(workspace_id, approval_id, actor_id, action="approve", comment=comment)

    async def reject(
        self, workspace_id: uuid.UUID, approval_id: uuid.UUID, actor_id: uuid.UUID, comment: str | None
    ) -> Approval:
        return await self.decide(workspace_id, approval_id, actor_id, action="reject", comment=comment)

    async def request_changes(
        self, workspace_id: uuid.UUID, approval_id: uuid.UUID, actor_id: uuid.UUID, comment: str | None
    ) -> Approval:
        return await self.decide(workspace_id, approval_id, actor_id, action="request_changes", comment=comment)

    async def invalidate_for_content(self, content_id: uuid.UUID, *, actor_id: uuid.UUID, reason: str) -> int:
        approvals = await self.repo.active_for_content(content_id)
        now = datetime.now(UTC)
        for approval in approvals:
            previous = approval.status
            approval.status = "invalidated" if previous == "approved" else "cancelled"
            approval.invalidated_at = now
            self.db.add(
                ApprovalHistory(
                    approval_id=approval.id,
                    action="invalidated",
                    actor_id=actor_id,
                    from_status=previous,
                    to_status=approval.status,
                    comment=reason,
                )
            )
            version = await self.db.get(ContentVersion, approval.content_version_id)
            if version is not None:
                version.is_approved = False
        await self.db.flush()
        return len(approvals)

    async def add_comment(
        self, workspace_id: uuid.UUID, approval_id: uuid.UUID, author_id: uuid.UUID, body: str
    ) -> ApprovalComment:
        approval = await self.repo.get(workspace_id, approval_id)
        if approval is None:
            raise NotFoundError("Approval not found", code="approval_not_found")
        comment = ApprovalComment(approval_id=approval.id, author_id=author_id, body=body)
        self.db.add(comment)
        await self.db.commit()
        await self.db.refresh(comment)
        return comment

    async def assert_current_approval(self, content_id: uuid.UUID, version_id: uuid.UUID) -> Approval:
        approval = await self.repo.approved_for_version(content_id, version_id)
        if approval is None:
            raise ForbiddenError(
                "Publishing requires an explicit approval for the current content version",
                code="approval_required",
            )
        return approval
