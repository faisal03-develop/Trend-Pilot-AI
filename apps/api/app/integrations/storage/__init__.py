from __future__ import annotations

from app.core.config import settings
from app.integrations.storage.base import StorageBackend, StoredObject


def get_storage() -> StorageBackend:
    provider = settings.storage_provider.lower()
    if provider == "local":
        from app.integrations.storage.local import LocalStorageBackend

        return LocalStorageBackend()
    if provider in {"s3", "r2", "minio"}:
        from app.integrations.storage.s3 import S3StorageBackend

        return S3StorageBackend()
    raise ValueError(f"Unsupported storage provider: {provider}")


def storage_status() -> dict:
    provider = settings.storage_provider.lower()
    configured = provider == "local" or bool(
        settings.storage_bucket and settings.storage_access_key and settings.storage_secret_key
    )
    return {"provider": provider, "configured": configured, "bucket": settings.storage_bucket}


__all__ = ["StorageBackend", "StoredObject", "get_storage", "storage_status"]
