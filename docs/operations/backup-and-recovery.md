# Backup and Recovery

## What to back up

- PostgreSQL database (all tenant data)
- Media storage bucket (S3) or local `media_data` volume
- `.env` secrets in a secure secret manager (never in the repository)
- Redis is transient; Celery jobs should be recoverable from database state

## Database backup

```bash
DATABASE_URL=postgresql://user:pass@host:5432/trendpilot \
BACKUP_DIR=/secure/backups \
./scripts/database/backup.sh
```

The script creates a timestamped `pg_dump` compressed with gzip. Schedule it daily and retain according to policy. Test restores regularly.

## Restore

```bash
gunzip -c backups/trendpilot-YYYYMMDDTHHMMSSZ.sql.gz | psql "$DATABASE_URL"
```

For a managed database, prefer point-in-time recovery where available.

## Media

- S3: enable versioning and lifecycle rules.
- Local storage: snapshot the `media_data` Docker volume or the configured `STORAGE_LOCAL_PATH`.

## Recovery drill

1. Provision an empty database.
2. Restore the latest dump.
3. Run `alembic upgrade head` to confirm the schema version matches the deployed code.
4. Restore media and verify a sample asset URL.
5. Start API, worker and beat; confirm `/health/ready`.
6. Verify login, a trend list and a published post record.
