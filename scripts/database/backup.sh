#!/usr/bin/env bash
set -euo pipefail
: "${DATABASE_URL:?DATABASE_URL is required}"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
mkdir -p "$BACKUP_DIR"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="$BACKUP_DIR/trendpilot-$STAMP.sql.gz"
pg_dump "$DATABASE_URL" | gzip > "$OUT"
echo "Backup written to $OUT"
