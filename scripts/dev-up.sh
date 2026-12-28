#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created .env from .env.example. Replace local secrets before any shared deployment."
fi

if command -v pg_isready >/dev/null && pg_isready >/dev/null 2>&1; then
  echo "PostgreSQL is already running."
else
  echo "Start PostgreSQL and Redis, or run: docker compose -f infrastructure/docker/docker-compose.yml up -d db redis"
fi

python3 -m venv services/api/.venv
services/api/.venv/bin/pip install -q -r services/api/requirements.txt
export PYTHONPATH="$ROOT/services/api:$ROOT/services/content-ingestion"
services/api/.venv/bin/python services/api/scripts/bootstrap.py
services/api/.venv/bin/uvicorn app.main:app --app-dir services/api --host 0.0.0.0 --port 8000
