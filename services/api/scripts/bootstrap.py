#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "api"))
sys.path.insert(0, str(ROOT / "services" / "content-ingestion"))

from app.db import Base, SessionLocal, engine, ensure_extensions, ensure_visual_schema
from app import models  # noqa: F401
from ingestion.pipeline import catalog_unpublished_works, ingest_thirukkural


def main() -> None:
    ensure_extensions()
    Base.metadata.create_all(bind=engine)
    ensure_visual_schema()
    db = SessionLocal()
    try:
        report = ingest_thirukkural(db, ROOT / "data" / "sample-content" / "thirukkural", publish=True)
        added = catalog_unpublished_works(db, ROOT / "data" / "catalog" / "works.json")
        print({"ingest": report, "catalog_added": added})
    finally:
        db.close()


if __name__ == "__main__":
    main()
