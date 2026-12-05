from __future__ import annotations

from app.modules.health.service import health_snapshot
from app.shared.schemas.common import HealthResponse
from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse.model_validate(await health_snapshot(include_redis=False))


@router.get("/live", response_model=HealthResponse)
async def live() -> HealthResponse:
    return HealthResponse(status="ok", checks={"process": "ok"})


@router.get("/ready", response_model=HealthResponse)
async def ready() -> HealthResponse:
    return HealthResponse.model_validate(await health_snapshot(include_redis=True))
