"""S3-compatible storage (AWS S3, Cloudflare R2, MinIO)."""

from __future__ import annotations

import asyncio

from app.core.config import settings
from app.core.exceptions import IntegrationNotConfiguredError
from app.integrations.storage.base import StorageBackend, StoredObject


class S3StorageBackend(StorageBackend):
    name = "s3"

    def __init__(self) -> None:
        if not settings.storage_bucket:
            raise IntegrationNotConfiguredError(
                "STORAGE_BUCKET is required for S3 storage", code="storage_not_configured"
            )
        if not settings.storage_access_key or not settings.storage_secret_key:
            raise IntegrationNotConfiguredError(
                "STORAGE_ACCESS_KEY and STORAGE_SECRET_KEY are required for S3 storage",
                code="storage_not_configured",
            )
        self.bucket = settings.storage_bucket
        self._client = None

    def _get_client(self):
        if self._client is None:
            import boto3

            self._client = boto3.client(
                "s3",
                region_name=settings.storage_region,
                endpoint_url=settings.storage_endpoint,
                aws_access_key_id=settings.storage_access_key,
                aws_secret_access_key=settings.storage_secret_key,
            )
        return self._client

    async def put(self, key: str, data: bytes, content_type: str) -> StoredObject:
        def _put() -> None:
            self._get_client().put_object(Bucket=self.bucket, Key=key, Body=data, ContentType=content_type)

        await asyncio.to_thread(_put)
        return StoredObject(key=key, url=self.public_url(key), size_bytes=len(data), content_type=content_type)

    async def get(self, key: str) -> bytes:
        def _get() -> bytes:
            response = self._get_client().get_object(Bucket=self.bucket, Key=key)
            return response["Body"].read()

        return await asyncio.to_thread(_get)

    async def delete(self, key: str) -> None:
        await asyncio.to_thread(lambda: self._get_client().delete_object(Bucket=self.bucket, Key=key))

    def public_url(self, key: str) -> str | None:
        if settings.storage_public_base_url:
            return f"{settings.storage_public_base_url.rstrip('/')}/{key}"
        if settings.storage_endpoint:
            return f"{settings.storage_endpoint.rstrip('/')}/{self.bucket}/{key}"
        return f"https://{self.bucket}.s3.{settings.storage_region}.amazonaws.com/{key}"

    async def exists(self, key: str) -> bool:
        def _exists() -> bool:
            try:
                self._get_client().head_object(Bucket=self.bucket, Key=key)
                return True
            except Exception:  # noqa: BLE001
                return False

        return await asyncio.to_thread(_exists)
