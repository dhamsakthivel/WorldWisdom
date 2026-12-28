from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AuditLog, ContentReview, IngestionJob, Passage, Work
from app.security import require_admin
from ingestion.pipeline import catalog_unpublished_works, ingest_thirukkural

router = APIRouter(prefix="/admin", dependencies=[Depends(require_admin)])

ROOT = Path(__file__).resolve().parents[4]
SOURCE_DIR = ROOT / "data" / "sample-content" / "thirukkural"
CATALOG = ROOT / "data" / "catalog" / "works.json"


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    return {
        "works": db.scalar(select(func.count()).select_from(Work)) or 0,
        "published_passages": db.scalar(select(func.count()).select_from(Passage).where(Passage.publication_status == "published")) or 0,
        "draft_passages": db.scalar(select(func.count()).select_from(Passage).where(Passage.publication_status != "published")) or 0,
        "reviews": db.scalar(select(func.count()).select_from(ContentReview)) or 0,
    }


@router.post("/ingest/thirukkural")
def ingest(publish: bool = True, db: Session = Depends(get_db)):
    job = IngestionJob(source_id="thirukkural-cc0", status="running", step="acquire")
    db.add(job)
    db.commit()
    try:
        report = ingest_thirukkural(db, SOURCE_DIR, publish=publish)
        catalog_unpublished_works(db, CATALOG)
        job.status = "completed"
        job.step = "publish" if publish else "review"
        job.report = report
        db.add(AuditLog(actor_id="admin", action="ingest", entity_type="work", entity_id="work.thirukkural", details=report))
        db.commit()
        return {"job_id": str(job.id), "report": report}
    except Exception as exc:
        job.status = "failed"
        job.report = {"error": str(exc)}
        db.commit()
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/publish/thirukkural")
def publish(db: Session = Depends(get_db)):
    work = db.get(Work, "work.thirukkural")
    if not work:
        raise HTTPException(status_code=404, detail="Work not ingested")
    passages = db.scalars(select(Passage).where(Passage.work_id == work.id)).all()
    if len(passages) != 1330:
        raise HTTPException(status_code=400, detail="Cannot publish incomplete Thirukkural")
    for passage in passages:
        passage.publication_status = "published"
    work.publication_status = "published"
    db.add(ContentReview(entity_type="work", entity_id=work.id, reviewer_role="admin", decision="published", notes="Admin publish"))
    db.add(AuditLog(actor_id="admin", action="publish", entity_type="work", entity_id=work.id, details={"passages": 1330}))
    db.commit()
    return {"ok": True, "published": 1330}


@router.post("/rollback/thirukkural")
def rollback(db: Session = Depends(get_db)):
    passages = db.scalars(select(Passage).where(Passage.work_id == "work.thirukkural")).all()
    for passage in passages:
        passage.publication_status = "in_review"
    work = db.get(Work, "work.thirukkural")
    if work:
        work.publication_status = "in_review"
    db.add(AuditLog(actor_id="admin", action="rollback", entity_type="work", entity_id="work.thirukkural", details={}))
    db.commit()
    return {"ok": True, "status": "in_review"}


@router.get("/passages")
def admin_passages(limit: int = 20, db: Session = Depends(get_db)):
    rows = db.scalars(select(Passage).order_by(Passage.ordinal).limit(limit)).all()
    return {
        "items": [
            {
                "id": row.id,
                "stable_ref": row.stable_ref,
                "original_text": row.original_text,
                "publication_status": row.publication_status,
                "version": row.version,
            }
            for row in rows
        ]
    }


@router.get("/audit")
def audit(db: Session = Depends(get_db)):
    rows = db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(50)).all()
    return {
        "items": [
            {
                "id": str(row.id),
                "action": row.action,
                "entity_type": row.entity_type,
                "entity_id": row.entity_id,
                "details": row.details,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
            for row in rows
        ]
    }
