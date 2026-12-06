# Deployment

## Prerequisites

- Docker Engine + Compose, or managed PostgreSQL 16 and Redis 7
- TLS certificate and DNS for the public hostname
- Gemini, LinkedIn and optional S3/SMTP credentials

## Steps

1. Clone the repository and copy `.env.example` to `.env`.
2. Generate strong secrets:
   - `APP_SECRET_KEY` and `JWT_SECRET_KEY`: at least 32 random characters.
   - `ENCRYPTION_KEY`: `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`.
3. Set `APP_ENV=production`, `APP_DEBUG=false`, real `CORS_ORIGINS`, `API_BASE_URL` and `APP_BASE_URL`.
4. Configure integration credentials.
5. Build and start:

```bash
docker compose up -d --build
```

6. Apply and seed:

```bash
docker compose exec api alembic upgrade head
docker compose exec api python /app/scripts/database/seed.py
```

7. Put a TLS-terminating proxy in front of Nginx (`8080`). The included Nginx config proxies `/api` to FastAPI, `/media-files` to stored media and `/` to Next.js.

## Processes

| Service | Command |
| --- | --- |
| API | `uvicorn app.main:app --host 0.0.0.0 --port 8000` |
| Worker | `celery -A app.workers.celery_app.celery_app worker --loglevel=INFO` |
| Beat | `celery -A app.workers.celery_app.celery_app beat --loglevel=INFO` |
| Web | `npm run start --workspace=@trendpilot/web` |

Use a process supervisor (Compose restart policy, systemd, Kubernetes) and run more than one worker replica for production load.

## Health and monitoring

- `/health` - basic status
- `/health/live` - process check
- `/health/ready` - database and Redis check (production fails readiness if Redis is unavailable)
- Structured JSON logs with request ids
- Optional Sentry via `SENTRY_DSN`
- Prometheus scrape config included in `infrastructure/monitoring/prometheus`

## Migrations

Run `alembic upgrade head` as a release step before starting new API replicas. Migrations are additive by default; review destructive changes manually.

## Rollback

1. Stop workers first to avoid processing jobs with incompatible code.
2. Deploy the previous image.
3. Use `alembic downgrade -1` only when the migration is explicitly reversible and no data loss is acceptable.
4. Restore from the most recent backup if needed.

## Scaling notes

- API and web are stateless; scale horizontally.
- Celery worker concurrency is bounded by provider rate limits.
- Beat must run as a single instance.
- PostgreSQL connection pool sizes must be sized across all API and worker replicas.
