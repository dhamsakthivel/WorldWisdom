from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.cache import cache_get, cache_set
from app.db import get_db
from app.models import Bookmark, Chapter, Feedback, Passage, ReadingProgress, Topic, UserPreference, UserProfile, Work
from app.security import create_token, get_current_user
from app.serializers import serialize_card

router = APIRouter()


@router.get("/health")
def health(db: Session = Depends(get_db)):
    published = db.scalar(select(func.count()).select_from(Passage).where(Passage.publication_status == "published")) or 0
    return {"status": "ok", "published_passages": published}


@router.post("/v1/guest/session")
def guest_session(db: Session = Depends(get_db)):
    user = UserProfile(is_guest=True, role="reader")
    db.add(user)
    db.flush()
    db.add(UserPreference(user_id=user.id))
    db.commit()
    return {"token": create_token(user.id, user.role), "user_id": str(user.id), "guest": True}


@router.get("/v1/feed")
def feed(
    mode: str = Query(default="sequential"),
    cursor: str | None = None,
    lang: str = "en",
    limit: int = Query(default=8, ge=1, le=20),
    interests: str | None = None,
    db: Session = Depends(get_db),
):
    cache_key = f"feed:{mode}:{cursor}:{lang}:{limit}:{interests}"
    cached = cache_get(cache_key)
    if cached:
        return cached
    start = int(cursor) if cursor and cursor.isdigit() else 1
    query = select(Passage).where(Passage.publication_status == "published", Passage.work_id == "work.thirukkural")
    if mode == "discovery":
        query = query.order_by(Passage.ordinal.desc())
        rows = db.scalars(query.offset(max(start - 1, 0)).limit(limit)).all()
        next_cursor = str(start + len(rows)) if len(rows) == limit else None
    elif mode == "personalized" and interests:
        from app.models import Chapter
        from app.topics_feed import interest_keys, rank_passages

        keys = interest_keys(interests)
        chapters = {row.id: row.number for row in db.scalars(select(Chapter)).all()}
        ranked = rank_passages(
            list(db.scalars(query.order_by(Passage.ordinal)).all()),
            keys,
            lambda passage: chapters.get(passage.chapter_id),
        )
        offset = int(cursor) if cursor and cursor.isdigit() else 0
        rows = ranked[offset : offset + limit]
        next_cursor = str(offset + len(rows)) if offset + len(rows) < len(ranked) else None
    else:
        query = query.where(Passage.ordinal >= start).order_by(Passage.ordinal)
        rows = db.scalars(query.limit(limit)).all()
        next_cursor = str(rows[-1].ordinal + 1) if len(rows) == limit else None
    payload = {
        "mode": mode if mode in {"personalized", "sequential", "discovery"} else "sequential",
        "items": [serialize_card(db, row, lang) for row in rows],
        "next_cursor": next_cursor,
    }
    cache_set(cache_key, payload, ttl=60)
    return payload


@router.get("/v1/passages/{passage_id}")
def get_passage(passage_id: str, lang: str = "en", db: Session = Depends(get_db)):
    passage = db.get(Passage, passage_id)
    if not passage or passage.publication_status != "published":
        raise HTTPException(status_code=404, detail="Passage not found")
    return serialize_card(db, passage, lang)


@router.get("/v1/passages/{passage_id}/study")
def study(passage_id: str, lang: str = "en", db: Session = Depends(get_db)):
    passage = db.get(Passage, passage_id)
    if not passage or passage.publication_status != "published":
        raise HTTPException(status_code=404, detail="Passage not found")
    card = serialize_card(db, passage, lang)
    from app.models import Interpretation, PassageRelation

    interpretations = db.scalars(
        select(Interpretation).where(Interpretation.passage_id == passage.id, Interpretation.publication_status == "published")
    ).all()
    related_ids = db.scalars(
        select(PassageRelation.to_passage_id).where(PassageRelation.from_passage_id == passage.id)
    ).all()
    related = []
    for rid in related_ids:
        rel = db.get(Passage, rid)
        if rel and rel.publication_status == "published":
            related.append({"id": rel.id, "stable_ref": rel.stable_ref, "original_text": rel.original_text})
    kinds = {row.kind: row for row in interpretations}
    related_ids = set(card.get("related_passage_ids") or [])
    if related_ids:
        related = [item for item in related if item["id"] in related_ids] or related
        for rid in related_ids:
            if not any(item["id"] == rid for item in related):
                rel = db.get(Passage, rid)
                if rel and rel.publication_status == "published":
                    related.append({"id": rel.id, "stable_ref": rel.stable_ref, "original_text": rel.original_text})
    sections = [
        {"id": "quick", "source_kind": "editorial", "body": card.get("headline")},
        {"id": "meaning", "source_kind": "editorial", "body": (card.get("simple_meaning") or {}).get("body")},
        {"id": "core", "source_kind": "editorial", "body": card.get("core_message")},
        {"id": "original", "source_kind": "quotation", "body": passage.original_text},
        {"id": "translation", "source_kind": "translation", "items": card["translations"]},
        {"id": "related", "source_kind": "quotation", "items": related},
    ]
    if card.get("optional_modern_example"):
        sections.append(
            {
                "id": "modern",
                "source_kind": "editorial",
                "body": card.get("optional_modern_example"),
                "provenance": "Editorial reflection, not a translation",
            }
        )
    if card.get("practical_takeaway"):
        sections.append({"id": "action", "source_kind": "editorial", "body": card.get("practical_takeaway")})
    if card.get("visual_status") != "approved_pilot":
        sections = [
            {"id": "original", "source_kind": "quotation", "body": passage.original_text},
            {"id": "translation", "source_kind": "translation", "items": card["translations"]},
            {"id": "related", "source_kind": "quotation", "items": related},
            {
                "id": "meaning",
                "source_kind": "editorial",
                "body": "A reviewed modern-language explanation for this teaching is still in editorial review.",
            },
        ]
    return {
        "passage": card,
        "sections": sections,
        "disclaimer": "Original quotations, translations, and World Wisdom editorial reflections are labeled separately.",
    }


@router.get("/v1/works")
def works(db: Session = Depends(get_db)):
    rows = db.scalars(select(Work).order_by(Work.title)).all()
    return {
        "items": [
            {
                "id": row.id,
                "slug": row.slug,
                "title": row.title,
                "title_original": row.title_original,
                "author": row.author,
                "original_language": row.original_language,
                "publication_status": row.publication_status,
                "available": row.publication_status == "published",
            }
            for row in rows
        ]
    }


@router.get("/v1/works/{work_id}/chapters")
def chapters(work_id: str, db: Session = Depends(get_db)):
    work = db.get(Work, work_id)
    if not work:
        raise HTTPException(status_code=404, detail="Work not found")
    rows = db.scalars(select(Chapter).where(Chapter.work_id == work_id).order_by(Chapter.number)).all()
    return {
        "work": {"id": work.id, "title": work.title, "publication_status": work.publication_status},
        "items": [
            {
                "id": row.id,
                "number": row.number,
                "stable_ref": row.stable_ref,
                "title_original": row.title_original,
                "title_en": row.title_en,
                "division_label": row.division_label,
            }
            for row in rows
        ],
    }


@router.get("/v1/chapters/{chapter_id}/passages")
def chapter_passages(chapter_id: str, lang: str = "en", db: Session = Depends(get_db)):
    rows = db.scalars(
        select(Passage)
        .where(Passage.chapter_id == chapter_id, Passage.publication_status == "published")
        .order_by(Passage.ordinal)
    ).all()
    return {"items": [serialize_card(db, row, lang) for row in rows]}


@router.get("/v1/search")
def search(q: str = Query(min_length=1), lang: str = "en", db: Session = Depends(get_db)):
    like = f"%{q}%"
    rows = list(
        db.scalars(
            select(Passage)
            .where(
                Passage.publication_status == "published",
                or_(Passage.original_text.ilike(like), Passage.stable_ref.ilike(like)),
            )
            .order_by(Passage.ordinal)
            .limit(30)
        ).all()
    )
    if not rows:
        from app.models import Translation

        trans_ids = db.scalars(
            select(Translation.passage_id).where(Translation.publication_status == "published", Translation.text.ilike(like)).limit(30)
        ).all()
        rows = [db.get(Passage, pid) for pid in trans_ids]
        rows = [row for row in rows if row]
    from app.visual import localized, pilot_map

    needle = q.strip().lower()
    seen = {row.id for row in rows}
    for passage_id, item in pilot_map().items():
        if passage_id in seen:
            continue
        blob = " ".join(
            filter(
                None,
                [
                    localized(item.get("headline"), lang),
                    localized(item.get("simple_meaning"), lang),
                    (item.get("headline") or {}).get("en"),
                    (item.get("simple_meaning") or {}).get("en"),
                ],
            )
        ).lower()
        if needle and needle in blob:
            passage = db.get(Passage, passage_id)
            if passage and passage.publication_status == "published":
                rows.append(passage)
                seen.add(passage_id)
    return {"query": q, "items": [serialize_card(db, row, lang) for row in rows[:30]]}


@router.get("/v1/topics")
def topics(db: Session = Depends(get_db)):
    rows = db.scalars(select(Topic).order_by(Topic.name_en)).all()
    return {
        "items": [
            {"id": row.id, "slug": row.slug, "name_en": row.name_en, "name_ta": row.name_ta, "name_hi": row.name_hi}
            for row in rows
        ]
    }


@router.get("/v1/me")
def me(user: UserProfile = Depends(get_current_user), db: Session = Depends(get_db)):
    prefs = db.get(UserPreference, user.id)
    progress = db.scalar(select(ReadingProgress).where(ReadingProgress.user_id == user.id))
    bookmarks = db.scalars(select(Bookmark).where(Bookmark.user_id == user.id)).all()
    return {
        "user_id": str(user.id),
        "guest": user.is_guest,
        "preferences": {
            "language": prefs.language if prefs else "en",
            "feed_mode": prefs.feed_mode if prefs else "sequential",
            "personalization_enabled": prefs.personalization_enabled if prefs else True,
            "interests": prefs.interests if prefs else None,
            "theme": prefs.theme if prefs else "system",
        },
        "progress": {"passage_id": progress.passage_id, "ordinal": progress.ordinal} if progress else None,
        "bookmark_count": len(bookmarks),
    }


@router.post("/v1/preferences")
def save_preferences(payload: dict, user: UserProfile = Depends(get_current_user), db: Session = Depends(get_db)):
    prefs = db.get(UserPreference, user.id) or UserPreference(user_id=user.id)
    for field in ["language", "feed_mode", "theme", "translation_edition"]:
        if field in payload:
            setattr(prefs, field, payload[field])
    if "personalization_enabled" in payload:
        prefs.personalization_enabled = bool(payload["personalization_enabled"])
    if "interests" in payload:
        prefs.interests = payload["interests"]
    if "analytics_consent" in payload:
        prefs.analytics_consent = bool(payload["analytics_consent"])
    db.add(prefs)
    db.commit()
    return {"ok": True}


@router.get("/v1/bookmarks")
def list_bookmarks(user: UserProfile = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Bookmark).where(Bookmark.user_id == user.id)).all()
    items = []
    for row in rows:
        passage = db.get(Passage, row.passage_id)
        if passage:
            items.append(serialize_card(db, passage))
    return {"items": items}


@router.post("/v1/bookmarks")
def add_bookmark(payload: dict, user: UserProfile = Depends(get_current_user), db: Session = Depends(get_db)):
    passage_id = payload.get("passage_id")
    passage = db.get(Passage, passage_id) if passage_id else None
    if not passage or passage.publication_status != "published":
        raise HTTPException(status_code=404, detail="Passage not found")
    existing = db.scalar(select(Bookmark).where(Bookmark.user_id == user.id, Bookmark.passage_id == passage_id))
    if not existing:
        db.add(Bookmark(user_id=user.id, passage_id=passage_id))
        db.commit()
    return {"ok": True, "passage_id": passage_id}


@router.delete("/v1/bookmarks/{passage_id}")
def delete_bookmark(passage_id: str, user: UserProfile = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.scalar(select(Bookmark).where(Bookmark.user_id == user.id, Bookmark.passage_id == passage_id))
    if existing:
        db.delete(existing)
        db.commit()
    return {"ok": True}


@router.post("/v1/progress")
def save_progress(payload: dict, user: UserProfile = Depends(get_current_user), db: Session = Depends(get_db)):
    passage = db.get(Passage, payload.get("passage_id"))
    if not passage:
        raise HTTPException(status_code=404, detail="Passage not found")
    row = db.scalar(select(ReadingProgress).where(ReadingProgress.user_id == user.id, ReadingProgress.work_id == passage.work_id))
    if not row:
        row = ReadingProgress(user_id=user.id, work_id=passage.work_id, passage_id=passage.id, ordinal=passage.ordinal)
        db.add(row)
    else:
        row.passage_id = passage.id
        row.ordinal = passage.ordinal
    db.commit()
    return {"ok": True, "ordinal": passage.ordinal}


@router.post("/v1/feedback")
def feedback(payload: dict, user: UserProfile = Depends(get_current_user), db: Session = Depends(get_db)):
    passage_id = payload.get("passage_id")
    if not db.get(Passage, passage_id):
        raise HTTPException(status_code=404, detail="Passage not found")
    db.add(Feedback(user_id=user.id, passage_id=passage_id, helpful=bool(payload.get("helpful", True))))
    db.commit()
    return {"ok": True}


@router.get("/v1/share/{passage_id}")
def share(passage_id: str, db: Session = Depends(get_db)):
    passage = db.get(Passage, passage_id)
    if not passage or passage.publication_status != "published":
        raise HTTPException(status_code=404, detail="Passage not found")
    card = serialize_card(db, passage)
    return {
        "title": f"{card['work']['title']} · {card['stable_ref']}",
        "text": f"{card['original_text']}\n\n{card['translation']['text'] if card['translation'] else ''}",
        "url_path": card["share_path"],
        "card": card,
    }
