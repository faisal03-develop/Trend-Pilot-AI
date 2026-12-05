"""TrendPilot AI FastAPI application."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import dispose_engine
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.shared.middleware.logging import AccessLogMiddleware
from app.shared.middleware.rate_limit import RateLimitMiddleware
from app.shared.middleware.request_id import RequestIDMiddleware

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger.info("application_starting", extra={"event": "application_starting", "env": str(settings.app_env)})
    if settings.storage_provider == "local":
        from pathlib import Path

        Path(settings.storage_local_path).mkdir(parents=True, exist_ok=True)
    yield
    await dispose_engine()
    logger.info("application_stopped", extra={"event": "application_stopped"})


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        description="Trend intelligence, AI research and LinkedIn content operations API.",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    app.add_middleware(GZipMiddleware, minimum_size=1024)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Workspace-ID", settings.request_id_header],
        expose_headers=["X-Request-ID", "X-Response-Time-ms", "X-RateLimit-Limit", "X-RateLimit-Remaining"],
    )
    app.add_middleware(AccessLogMiddleware)
    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(RequestIDMiddleware, header_name=settings.request_id_header)
    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    if settings.storage_provider == "local":
        from pathlib import Path

        Path(settings.storage_local_path).mkdir(parents=True, exist_ok=True)
        app.mount("/media-files", StaticFiles(directory=settings.storage_local_path), name="media-files")

    @app.get("/", include_in_schema=False)
    async def root() -> dict:
        return {
            "name": settings.app_name,
            "version": "0.1.0",
            "docs": "/docs",
            "api": settings.api_v1_prefix,
        }

    @app.get("/health", include_in_schema=False)
    async def health_root() -> dict:
        return {"status": "ok", "version": "0.1.0"}

    @app.get("/metrics", include_in_schema=False)
    async def metrics() -> PlainTextResponse:
        return PlainTextResponse(
            "# HELP trendpilot_up Application is running.\n"
            "# TYPE trendpilot_up gauge\n"
            "trendpilot_up 1\n"
            "# HELP trendpilot_info Build information.\n"
            "# TYPE trendpilot_info gauge\n"
            'trendpilot_info{version="0.1.0"} 1\n',
            media_type="text/plain; version=0.0.4",
        )

    return app


app = create_app()
