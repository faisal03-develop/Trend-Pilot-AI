#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
test -f .env || cp .env.example .env
cd apps/api
uv venv --python 3.12 .venv
uv pip install -e '.[dev]'
echo "Backend ready. Copy .env.example to .env and configure secrets, then run: make migrate && make seed"
