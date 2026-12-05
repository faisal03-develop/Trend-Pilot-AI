"""Typed application configuration validated at startup."""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Any

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from app.core.constants import Environment


def _split_csv(value: Any) -> Any:
    if isinstance(value, str) and not value.startswith("["):
        return [part.strip() for part in value.split(",") if part.strip()]
    return value


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../../.env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "TrendPilot AI"
    app_env: Environment = Environment.DEVELOPMENT
    app_debug: bool = False
    app_secret_key: str = "dev-insecure-secret-change-me"
    app_base_url: str = "http://localhost:3000"
    api_base_url: str = "http://localhost:8000"
    api_v1_prefix: str = "/api/v1"
    cors_origins: Annotated[list[str], NoDecode] = Field(default_factory=lambda: ["http://localhost:3000"])

    # Database / cache
    database_url: str = "postgresql+asyncpg://trendpilot:trendpilot@localhost:5432/trendpilot"
    database_pool_size: int = 10
    database_max_overflow: int = 20
    redis_url: str = "redis://localhost:6379/0"

    # Auth
    jwt_secret_key: str = "dev-jwt-secret-change-me-at-least-32-chars"
    jwt_algorithm: str = "HS256"
    jwt_issuer: str = "trendpilot-ai"
    jwt_audience: str = "trendpilot-api"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 14

    # AI
    gemini_api_key: str | None = None
    gemini_text_model: str = "gemini-2.5-flash"
    gemini_image_model: str = "gemini-2.5-flash-image"
    ai_provider: str = "gemini"
    ai_max_retries: int = 2
    ai_request_timeout_seconds: float = 60.0

    # LinkedIn
    linkedin_client_id: str | None = None
    linkedin_client_secret: str | None = None
    linkedin_redirect_uri: str = "http://localhost:8000/api/v1/integrations/linkedin/callback/redirect"
    linkedin_api_version: str = "202611"
    linkedin_scopes: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["openid", "profile", "email", "w_member_social"]
    )

    # Instagram (API with Instagram Login)
    instagram_app_id: str | None = None
    instagram_app_secret: str | None = None
    instagram_redirect_uri: str = "http://localhost:8000/api/v1/integrations/instagram/callback/redirect"
    instagram_api_version: str = "v27.0"
    instagram_scopes: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["instagram_business_basic", "instagram_business_content_publish"]
    )

    # Reddit (permission gated)
    reddit_client_id: str | None = None
    reddit_client_secret: str | None = None
    reddit_user_agent: str = "trendpilot-ai/0.1 by TrendPilot"
    reddit_enabled: bool = False

    # Google Trends (official access gated)
    google_trends_enabled: bool = False

    # Email
    email_provider: str = "console"
    email_from: str = "noreply@trendpilot.ai"
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_use_tls: bool = True

    # Storage
    storage_provider: str = "local"
    storage_bucket: str = "trendpilot-media"
    storage_endpoint: str | None = None
    storage_region: str = "auto"
    storage_access_key: str | None = None
    storage_secret_key: str | None = None
    storage_local_path: str = "/tmp/trendpilot-media"
    storage_public_base_url: str | None = None
    storage_max_upload_bytes: int = 10 * 1024 * 1024

    # Encryption
    encryption_key: str = "dev-fernet-key-change-me"

    # Observability
    sentry_dsn: str | None = None
    log_level: str = "INFO"
    log_json: bool = True
    request_id_header: str = "X-Request-ID"
    slow_request_ms: int = 1500

    # Rate limiting
    rate_limit_enabled: bool = True
    rate_limit_login_per_minute: int = 10
    rate_limit_password_reset_per_minute: int = 5
    rate_limit_api_per_minute: int = 120

    # SaaS defaults
    billing_enabled: bool = False
    default_plan_slug: str = "free"
    free_plan_ai_generations: int = 50
    free_plan_connected_accounts: int = 1

    # Trend intelligence
    trend_weight_momentum: float = 0.30
    trend_weight_relevance: float = 0.25
    trend_weight_engagement: float = 0.20
    trend_weight_credibility: float = 0.15
    trend_weight_novelty: float = 0.10
    trend_cluster_similarity_threshold: float = 0.18
    trend_observation_window_hours: int = 24

    # Workers
    celery_broker_url: str | None = None
    celery_result_backend: str | None = None
    collection_hn_interval_minutes: int = 30
    collection_rss_interval_minutes: int = 45
    trend_consolidation_interval_minutes: int = 30
    trend_scoring_interval_minutes: int = 60
    analytics_collection_interval_minutes: int = 360
    cleanup_interval_hours: int = 24

    @field_validator("cors_origins", "linkedin_scopes", "instagram_scopes", mode="before")
    @classmethod
    def parse_csv(cls, value: Any) -> Any:
        return _split_csv(value)

    @property
    def is_production(self) -> bool:
        return self.app_env == Environment.PRODUCTION

    @property
    def is_testing(self) -> bool:
        return self.app_env == Environment.TESTING

    @property
    def celery_broker(self) -> str:
        return self.celery_broker_url or self.redis_url

    @property
    def celery_backend(self) -> str:
        return self.celery_result_backend or self.redis_url

    @property
    def sync_database_url(self) -> str:
        return self.database_url.replace("+asyncpg", "").replace("+aiosqlite", "")

    @model_validator(mode="after")
    def validate_production_secrets(self) -> Settings:
        if self.is_production:
            problems: list[str] = []
            if "change-me" in self.app_secret_key or len(self.app_secret_key) < 32:
                problems.append("APP_SECRET_KEY must be a strong secret in production")
            if "change-me" in self.jwt_secret_key or len(self.jwt_secret_key) < 32:
                problems.append("JWT_SECRET_KEY must be a strong secret in production")
            if "change-me" in self.encryption_key:
                problems.append("ENCRYPTION_KEY must be configured in production")
            if problems:
                raise ValueError("; ".join(problems))
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
