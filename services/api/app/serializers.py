from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Chapter, ContentCard, Interpretation, Passage, Translation, Work
from app.visual import apply_visual


def translation_map(db: Session, passage_id: str) -> dict[str, dict]:
    rows = db.scalars(
        select(Translation).where(Translation.passage_id == passage_id, Translation.publication_status == "published")
    ).all()
    out = {}
    for row in rows:
        out[row.edition_id] = {
            "edition_id": row.edition_id,
            "language": row.language,
            "translator": row.translator,
            "text": row.text,
            "kind": row.kind,
            "source_kind": "translation",
        }
    return out


def interpretation_map(db: Session, passage_id: str) -> dict[str, dict]:
    rows = db.scalars(
        select(Interpretation).where(
            Interpretation.passage_id == passage_id, Interpretation.publication_status == "published"
        )
    ).all()
    return {
        row.kind: {
            "kind": row.kind,
            "language": row.language,
            "body": row.body,
            "source_kind": row.source_kind,
            "provenance": row.provenance,
        }
        for row in rows
    }


def serialize_card(db: Session, passage: Passage, lang: str = "en") -> dict:
    work = db.get(Work, passage.work_id)
    chapter = db.get(Chapter, passage.chapter_id)
    card = db.scalar(select(ContentCard).where(ContentCard.passage_id == passage.id))
    translations = translation_map(db, passage.id)
    interpretations = interpretation_map(db, passage.id)
    preferred = translations.get("edition.thirukkural.en.pope1886") or next(iter(translations.values()), None)
    meaning = interpretations.get("simple_meaning")
    action = interpretations.get("action")
    payload = {
        "id": passage.id,
        "stable_ref": passage.stable_ref,
        "ordinal": passage.ordinal,
        "work": {
            "id": work.id if work else passage.work_id,
            "title": work.title if work else "",
            "title_original": work.title_original if work else None,
            "author": work.author if work else None,
        },
        "chapter": {
            "id": chapter.id if chapter else passage.chapter_id,
            "number": chapter.number if chapter else None,
            "title_original": chapter.title_original if chapter else None,
            "title_en": chapter.title_en if chapter else None,
            "division_label": chapter.division_label if chapter else None,
        },
        "original_language": passage.original_language,
        "original_text": passage.original_text,
        "original_lines": passage.original_lines,
        "translation": preferred,
        "translations": list(translations.values()),
        "simple_meaning": meaning,
        "practical_application": action,
        "background_image": card.background_image if card else None,
        "audio": {"mode": "device-tts", "language": passage.original_language},
        "share_path": f"/p/{passage.id}",
        "ui_language": lang,
        "source_labels": {
            "original": "quotation",
            "translation": "translation",
            "simple_meaning": meaning["source_kind"] if meaning else None,
            "practical_application": "editorial",
        },
    }
    return apply_visual(payload, lang)
