"""Deterministic publishing idempotency keys."""

from __future__ import annotations

import uuid

from app.shared.utils.normalization import content_hash


def default_key(
    *, content_id: uuid.UUID, version_id: uuid.UUID, account_id: uuid.UUID, explicit: str | None = None
) -> str:
    if explicit:
        return explicit[:128]
    digest = content_hash(str(content_id), str(version_id), str(account_id))
    return f"publish:{digest[:48]}"
