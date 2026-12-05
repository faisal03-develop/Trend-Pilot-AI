"""Immutable content version construction and hashing."""

from __future__ import annotations

import uuid
from typing import Any

from app.modules.content.models import ContentPost, ContentVersion
from app.shared.utils.normalization import content_hash


def build_content_hash(
    *,
    title: str,
    body: str | None,
    hook: str | None,
    conclusion: str | None,
    call_to_action: str | None,
    hashtags: list[str] | None,
) -> str:
    return content_hash(title, body, hook, conclusion, call_to_action, ",".join(hashtags or []))


def make_version(
    post: ContentPost,
    *,
    version: int,
    title: str,
    body: str | None,
    hook: str | None,
    conclusion: str | None,
    call_to_action: str | None,
    hashtags: list[str] | None,
    change_summary: str | None,
    created_by_id: uuid.UUID | None,
) -> ContentVersion:
    return ContentVersion(
        content_post_id=post.id,
        workspace_id=post.workspace_id,
        version=version,
        title=title,
        body=body,
        hook=hook,
        conclusion=conclusion,
        call_to_action=call_to_action,
        hashtags=hashtags or [],
        change_summary=change_summary,
        content_hash=build_content_hash(
            title=title,
            body=body,
            hook=hook,
            conclusion=conclusion,
            call_to_action=call_to_action,
            hashtags=hashtags,
        ),
        created_by_id=created_by_id,
    )


def version_snapshot(version: ContentVersion) -> dict[str, Any]:
    return {
        "id": str(version.id),
        "version": version.version,
        "title": version.title,
        "body": version.body,
        "hook": version.hook,
        "conclusion": version.conclusion,
        "call_to_action": version.call_to_action,
        "hashtags": version.hashtags,
        "content_hash": version.content_hash,
    }
