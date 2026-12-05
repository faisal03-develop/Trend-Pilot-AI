"""Celery application and beat schedule."""

from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "trendpilot",
    broker=settings.celery_broker,
    backend=settings.celery_backend,
    include=[
        "app.workers.tasks.collection",
        "app.workers.tasks.trend_analysis",
        "app.workers.tasks.research",
        "app.workers.tasks.content_generation",
        "app.workers.tasks.media_generation",
        "app.workers.tasks.publishing",
        "app.workers.tasks.analytics",
        "app.workers.tasks.notifications",
        "app.workers.tasks.cleanup",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=15 * 60,
    task_soft_time_limit=13 * 60,
    worker_max_tasks_per_child=200,
    broker_connection_retry_on_startup=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
)

celery_app.conf.beat_schedule = {
    "collect-hackernews": {
        "task": "collection.collect_scheduled",
        "schedule": settings.collection_hn_interval_minutes * 60,
        "args": ("hackernews",),
    },
    "collect-rss": {
        "task": "collection.collect_scheduled",
        "schedule": settings.collection_rss_interval_minutes * 60,
        "args": ("rss",),
    },
    "collect-news": {
        "task": "collection.collect_scheduled",
        "schedule": settings.collection_rss_interval_minutes * 60,
        "args": ("news",),
    },
    "consolidate-trends": {
        "task": "trends.analyze_workspaces",
        "schedule": settings.trend_consolidation_interval_minutes * 60,
    },
    "score-trends": {
        "task": "trends.score_active",
        "schedule": settings.trend_scoring_interval_minutes * 60,
    },
    "run-scheduled-posts": {
        "task": "publishing.run_due",
        "schedule": 60.0,
    },
    "retry-publishing": {
        "task": "publishing.retry_due",
        "schedule": 120.0,
    },
    "sync-analytics": {
        "task": "analytics.sync_all",
        "schedule": settings.analytics_collection_interval_minutes * 60,
    },
    "cleanup": {
        "task": "maintenance.cleanup",
        "schedule": crontab(hour=3, minute=0),
    },
}
