from __future__ import annotations

import base64

import pytest

# 1x1 transparent PNG.
PIXEL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
)


@pytest.mark.asyncio
async def test_media_upload_list_and_delete(auth, client):
    response = await client.post(
        "/api/v1/media/upload",
        headers=auth["headers"],
        files={"file": ("pixel.png", PIXEL_PNG, "image/png")},
    )
    assert response.status_code == 201, response.text
    asset = response.json()
    assert asset["mime_type"] == "image/png"
    assert asset["size_bytes"] == len(PIXEL_PNG)
    assert asset["status"] == "ready"
    assert asset["width"] == 1
    assert asset["height"] == 1

    listed = await client.get("/api/v1/media", headers=auth["headers"])
    assert listed.status_code == 200, listed.text
    assert listed.json()["total"] == 1

    fetched = await client.get(f"/api/v1/media/{asset['id']}", headers=auth["headers"])
    assert fetched.status_code == 200

    deleted = await client.delete(f"/api/v1/media/{asset['id']}", headers=auth["headers"])
    assert deleted.status_code == 200

    missing = await client.get(f"/api/v1/media/{asset['id']}", headers=auth["headers"])
    assert missing.status_code == 404


@pytest.mark.asyncio
async def test_media_upload_rejects_unsupported_type(auth, client):
    response = await client.post(
        "/api/v1/media/upload",
        headers=auth["headers"],
        files={"file": ("script.html", b"<script>alert(1)</script>", "text/html")},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "unsupported_media_type"


@pytest.mark.asyncio
async def test_analytics_reports_unavailable_metrics_instead_of_zero(auth, client):
    response = await client.get("/api/v1/analytics/overview", headers=auth["headers"])
    assert response.status_code == 200, response.text
    body = response.json()

    assert body["published_posts"] == 0
    assert body["impressions"] is None
    assert body["reactions"] is None
    assert body["engagement_rate"] is None
    assert set(body["unavailable_metrics"]) == {
        "impressions",
        "reactions",
        "comments",
        "reposts",
        "clicks",
        "engagement_rate",
    }

    posts = await client.get("/api/v1/analytics/posts", headers=auth["headers"])
    assert posts.status_code == 200
    assert posts.json() == []
