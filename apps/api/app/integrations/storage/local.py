"""Local filesystem storage for development and tests."""

from __future__ import annotations

import asyncio
from pathlib import Path

from app.core.config import settings
from app.integrations.storage.base import StorageBackend, StoredObject


class LocalStorageBackend(StorageBackend):
    name = "local"

    def __init__(self, root: str | None = None, base_url: str | None = None) -> None:
        self.root = Path(root or settings.storage_local_path)
        self.base_url = (base_url or settings.storage_public_base_url or f"{settings.api_base_url}/media-files").rstrip(
            "/"
        )

    def _path(self, key: str) -> Path:
        safe = key.replace("..", "_").lstrip("/")
        return self.root / safe

    async def put(self, key: str, data: bytes, content_type: str) -> StoredObject:
        path = self._path(key)
        await asyncio.to_thread(path.parent.mkdir, parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_bytes, data)
        return StoredObject(key=key, url=self.public_url(key), size_bytes=len(data), content_type=content_type)

    async def get(self, key: str) -> bytes:
        return await asyncio.to_thread(self._path(key).read_bytes)

    async def delete(self, key: str) -> None:
        path = self._path(key)
        if await asyncio.to_thread(path.exists):
            await asyncio.to_thread(path.unlink)

    def public_url(self, key: str) -> str | None:
        return f"{self.base_url}/{key.lstrip('/')}"

    async def exists(self, key: str) -> bool:
        return await asyncio.to_thread(self._path(key).exists)
