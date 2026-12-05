from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_login_refresh_and_me(client: AsyncClient, auth):
    response = await client.get("/api/v1/auth/me", headers=auth["headers"])
    assert response.status_code == 200
    assert response.json()["email"] == auth["email"]

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": auth["email"], "password": auth["password"]},
    )
    assert login.status_code == 200
    tokens = login.json()

    refreshed = await client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert refreshed.status_code == 200
    assert refreshed.json()["access_token"]

    reused = await client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert reused.status_code == 401
    assert reused.json()["error"]["code"] in {"token_reuse_detected", "refresh_reuse_detected", "invalid_token"}


@pytest.mark.asyncio
async def test_login_rejects_bad_password(client: AsyncClient, auth):
    response = await client.post("/api/v1/auth/login", json={"email": auth["email"], "password": "WrongPassword123"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_workspace_isolation(client: AsyncClient, auth):
    other = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "other@example.com",
            "password": "SuperSecret123",
            "full_name": "Other User",
            "workspace_name": "Other Workspace",
        },
    )
    assert other.status_code == 201
    other_token = other.json()["access_token"]

    response = await client.get(
        f"/api/v1/workspaces/{auth['workspace_id']}/members",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert response.status_code == 404
