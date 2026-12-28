from fastapi.testclient import TestClient
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services" / "api"))
sys.path.insert(0, str(ROOT / "services" / "content-ingestion"))

from app.main import app

client = TestClient(app)


def test_admin_endpoints_reject_anonymous_access():
    assert client.post("/admin/ingest/thirukkural").status_code == 403
    assert client.get("/admin/audit").status_code == 403
