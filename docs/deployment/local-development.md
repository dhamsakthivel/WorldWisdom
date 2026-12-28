# Local development

1. Copy `.env.example` to `.env` and replace local secrets.
2. Start PostgreSQL 16 with pgvector and Redis.
3. `python3 -m venv services/api/.venv && services/api/.venv/bin/pip install -r services/api/requirements.txt`
4. `PYTHONPATH=services/api:services/content-ingestion services/api/.venv/bin/python services/api/scripts/bootstrap.py`
5. `PYTHONPATH=services/api:services/content-ingestion services/api/.venv/bin/uvicorn app.main:app --app-dir services/api --port 8000`
6. `cd apps/web && npm install && npm run dev`
7. `cd apps/admin && npm install && npm run dev -- --port 3001`
8. `cd apps/mobile && flutter run --dart-define=API_BASE=http://localhost:8000`

iOS builds require macOS and Xcode. Do not invent signing certificates.
