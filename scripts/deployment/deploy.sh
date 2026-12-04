#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
docker compose pull
docker compose build
docker compose run --rm api alembic upgrade head
docker compose up -d
