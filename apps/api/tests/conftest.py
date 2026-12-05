from __future__ import annotations

import os
import uuid
from pathlib import Path

import pytest_asyncio

os.environ.update(
    {
        "APP_ENV": "testing",
        "APP_SECRET_KEY": "test-app-secret-key-that-is-long-enough",
        "JWT_SECRET_KEY": "test-jwt-secret-key-that-is-long-enough",
        "ENCRYPTION_KEY": "test-encryption-key",
        "AI_PROVIDER": "stub",
        "STORAGE_PROVIDER": "local",
        "STORAGE_LOCAL_PATH": "/tmp/trendpilot-test-media",
        "RATE_LIMIT_ENABLED": "false",
        "EMAIL_PROVIDER": "console",
        "REDDIT_ENABLED": "false",
        "BILLING_ENABLED": "false",
        "CELERY_BROKER_URL": "memory://",
        "CELERY_RESULT_BACKEND": "cache+memory://",
    }
)

from app.core.bootstrap import seed_reference_data  # noqa: E402
from app.core.database import Base, get_db  # noqa: E402
from app.main import app as fastapi_app  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine  # noqa: E402


@pytest_asyncio.fixture
async def engine(tmp_path: Path):
    database_path = tmp_path / f"test-{uuid.uuid4().hex}.db"
    test_engine = create_async_engine(
        f"sqlite+aiosqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield test_engine
    await test_engine.dispose()


@pytest_asyncio.fixture
async def session_factory(engine):
    return async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False, autoflush=False)


@pytest_asyncio.fixture
async def seeded(engine, session_factory):
    async with session_factory() as session:
        await seed_reference_data(session)
    return engine


@pytest_asyncio.fixture
async def client(seeded, session_factory):
    async def override_get_db():
        async with session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    fastapi_app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=fastapi_app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client
    fastapi_app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def auth(client):
    email = f"user-{uuid.uuid4().hex[:8]}@example.com"
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "SuperSecret123",
            "full_name": "Test User",
            "workspace_name": "Test Workspace",
        },
    )
    assert response.status_code == 201, response.text
    payload = response.json()
    workspace_id = payload["workspaces"][0]["id"]
    return {
        "email": email,
        "password": "SuperSecret123",
        "token": payload["access_token"],
        "refresh_token": payload["refresh_token"],
        "workspace_id": workspace_id,
        "user_id": payload["user"]["id"],
        "headers": {
            "Authorization": f"Bearer {payload['access_token']}",
            "X-Workspace-ID": workspace_id,
        },
    }
