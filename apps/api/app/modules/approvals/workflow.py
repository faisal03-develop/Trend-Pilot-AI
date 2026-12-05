"""Approval invariants enforced independently of the frontend."""

from __future__ import annotations

from app.core.exceptions import ConflictError
from app.modules.approvals.models import Approval
from app.modules.content.models import ContentPost, ContentVersion
from app.shared.enums.status import ContentStatus


def ensure_approval_is_current(approval: Approval, post: ContentPost, version: ContentVersion) -> None:
    if approval.status != "pending":
        raise ConflictError("This approval is no longer pending", code="approval_not_pending")
    if post.current_version_id != version.id or approval.content_version_id != version.id:
        raise ConflictError(
            "The content changed after this approval was requested. A new approval is required.",
            code="stale_approval",
        )
    if approval.content_hash != version.content_hash:
        raise ConflictError(
            "The approved content hash does not match the current version",
            code="approval_version_mismatch",
        )


def status_for_action(action: str) -> tuple[str, str]:
    mapping = {
        "approve": ("approved", str(ContentStatus.APPROVED)),
        "reject": ("rejected", str(ContentStatus.REJECTED)),
        "request_changes": ("changes_requested", str(ContentStatus.CHANGES_REQUESTED)),
    }
    if action not in mapping:
        raise ValueError(f"Unsupported approval action: {action}")
    return mapping[action]
