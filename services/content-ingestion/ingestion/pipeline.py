from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    AudioAsset,
    Chapter,
    ContentCard,
    ContentReview,
    Edition,
    Interpretation,
    License,
    Passage,
    PassageRelation,
    PassageTopic,
    Topic,
    Translation,
    Work,
)
from ingestion.thirukkural import build_package

TOPICS = [
    ("topic.anger", "anger", "Anger", "சினம்", "क्रोध"),
    ("topic.stress", "stress", "Stress", "மன அழுத்தம்", "तनाव"),
    ("topic.patience", "patience", "Patience", "பொறை", "धैर्य"),
    ("topic.love", "love", "Love", "அன்பு", "प्रेम"),
    ("topic.friendship", "friendship", "Friendship", "நட்பு", "मित्रता"),
    ("topic.learning", "learning", "Learning", "கல்வி", "सीखना"),
    ("topic.wealth", "wealth", "Wealth", "பொருள்", "धन"),
    ("topic.courage", "courage", "Courage", "வீரம்", "साहस"),
    ("topic.kindness", "kindness", "Kindness", "அருள்", "दया"),
    ("topic.justice", "justice", "Justice", "நீதி", "न्याय"),
    ("topic.speech", "speech", "Communication", "சொல்", "संवाद"),
    ("topic.leadership", "leadership", "Leadership", "தலைமை", "नेतृत्व"),
    ("topic.self-discipline", "self-discipline", "Self-discipline", "ஒழுக்கம்", "आत्मसंयम"),
    ("topic.purpose", "purpose", "Purpose", "நோக்கம்", "उद्देश्य"),
]


def upsert_topics(db: Session) -> None:
    for topic_id, slug, en, ta, hi in TOPICS:
        existing = db.get(Topic, topic_id)
        if existing:
            continue
        db.add(Topic(id=topic_id, slug=slug, name_en=en, name_ta=ta, name_hi=hi))
    db.flush()


def ingest_thirukkural(db: Session, source_dir: Path, publish: bool = True) -> dict:
    package = build_package(source_dir)
    license_row = db.scalar(select(License).where(License.code == "CC0-1.0"))
    if not license_row:
        license_row = License(
            code="CC0-1.0",
            name="CC0 1.0 Universal",
            url="https://creativecommons.org/publicdomain/zero/1.0/",
            redistribution_rights="permitted",
            attribution_requirements="Cite Tiruvalluvar, translators, and the CC0 dataset.",
            adaptation_permissions="permitted",
            ai_processing_permissions="permitted for original educational explanations",
            geographic_restrictions="none recorded",
        )
        db.add(license_row)
        db.flush()

    work = db.get(Work, "work.thirukkural")
    if not work:
        work = Work(
            id="work.thirukkural",
            slug="thirukkural",
            title="Thirukkural",
            title_original="திருக்குறள்",
            author="Tiruvalluvar",
            original_language="ta",
            tradition="Tamil classical",
            publication_status="published" if publish else "in_review",
            summary="A classical Tamil work of 1,330 couplets on virtue, wealth, and love.",
        )
        db.add(work)
    else:
        work.publication_status = "published" if publish else work.publication_status

    editions = [
        Edition(
            id="edition.thirukkural.ta.canonical-cc0",
            work_id=work.id,
            license_id=license_row.id,
            source_url="https://github.com/ashwingopalsamy/thirukkural-tamil-dataset",
            translator=None,
            edition_label="Tamil canonical text, CC0 digital edition",
            language="ta",
            public_domain_determination="Ancient public-domain classic; dataset released CC0-1.0",
            redistribution_rights="permitted",
            attribution_requirements="Tiruvalluvar; CC0 dataset citation",
            adaptation_permissions="permitted",
            ai_processing_permissions="permitted",
            geographic_restrictions="none recorded",
            verification_status="verified",
            immutable_source_hash=package["source_hash"],
        ),
        Edition(
            id="edition.thirukkural.en.pope1886",
            work_id=work.id,
            license_id=license_row.id,
            source_url="https://github.com/ashwingopalsamy/thirukkural-tamil-dataset",
            translator="G. U. Pope",
            edition_label="The Sacred Kurral, 1886",
            publication_year=1886,
            language="en",
            public_domain_determination="Published 1886; public domain by age",
            redistribution_rights="permitted",
            attribution_requirements="G. U. Pope, 1886",
            adaptation_permissions="permitted",
            ai_processing_permissions="permitted",
            geographic_restrictions="none recorded",
            verification_status="verified",
        ),
        Edition(
            id="edition.thirukkural.en.drew-lazarus",
            work_id=work.id,
            license_id=license_row.id,
            source_url="https://github.com/ashwingopalsamy/thirukkural-tamil-dataset",
            translator="W. H. Drew and John Lazarus",
            edition_label="Drew 1840/1852; Lazarus completion",
            publication_year=1885,
            language="en",
            public_domain_determination="19th-century public-domain translation",
            redistribution_rights="permitted",
            attribution_requirements="W. H. Drew and John Lazarus",
            adaptation_permissions="permitted",
            ai_processing_permissions="permitted",
            geographic_restrictions="none recorded",
            verification_status="verified",
        ),
    ]
    for edition in editions:
        if not db.get(Edition, edition.id):
            db.add(edition)
    db.flush()
    upsert_topics(db)

    status = "published" if publish else "in_review"
    for chapter in package["chapters"]:
        if not db.get(Chapter, chapter["id"]):
            db.add(
                Chapter(
                    id=chapter["id"],
                    work_id=work.id,
                    number=chapter["number"],
                    stable_ref=chapter["stable_ref"],
                    title_original=chapter["title_original"],
                    title_en=chapter["title_en"],
                    division_label=chapter["division_label"],
                )
            )
    db.flush()

    created = 0
    for item in package["passages"]:
        passage = db.get(Passage, item["id"])
        if passage and passage.content_hash == item["content_hash"]:
            passage.publication_status = status
            db.flush()
            _ensure_translation(db, item["id"], "edition.thirukkural.en.pope1886", "G. U. Pope", item["pope"], "verse", status)
            _ensure_translation(
                db, item["id"], "edition.thirukkural.en.drew-lazarus", "W. H. Drew / John Lazarus", item["drew"], "prose", status
            )
            _ensure_card(db, item, status)
            _ensure_topics(db, item)
            _ensure_audio(db, item["id"], status)
            continue
        if passage and passage.content_hash != item["content_hash"]:
            passage.original_text = item["original_text"]
            passage.original_lines = item["original_lines"]
            passage.content_hash = item["content_hash"]
            passage.version += 1
            passage.publication_status = status
        else:
            passage = Passage(
                id=item["id"],
                work_id=work.id,
                edition_id="edition.thirukkural.ta.canonical-cc0",
                chapter_id=f"tk.ch.{item['chapter_number']:03d}",
                ordinal=item["ordinal"],
                stable_ref=item["stable_ref"],
                original_language="ta",
                original_text=item["original_text"],
                original_lines=item["original_lines"],
                content_hash=item["content_hash"],
                publication_status=status,
            )
            db.add(passage)
            created += 1
        db.flush()
        _ensure_translation(db, item["id"], "edition.thirukkural.en.pope1886", "G. U. Pope", item["pope"], "verse", status)
        _ensure_translation(
            db, item["id"], "edition.thirukkural.en.drew-lazarus", "W. H. Drew / John Lazarus", item["drew"], "prose", status
        )
        _ensure_interpretation(db, item, status)
        _ensure_card(db, item, status)
        _ensure_topics(db, item)
        _ensure_audio(db, item["id"], status)

    db.flush()
    _ensure_relations(db)
    db.add(
        ContentReview(
            entity_type="work",
            entity_id=work.id,
            reviewer_role="editor",
            decision="approved" if publish else "submitted",
            notes="Phase 1 Thirukkural ingest from CC0 dataset. Original Tamil and public-domain English only.",
        )
    )
    db.commit()
    return {"created": created, "passages": 1330, "status": status, "source_hash": package["source_hash"]}


def _ensure_translation(db: Session, passage_id: str, edition_id: str, translator: str, text: str, kind: str, status: str) -> None:
    existing = db.scalar(
        select(Translation).where(Translation.passage_id == passage_id, Translation.edition_id == edition_id)
    )
    if existing:
        existing.text = text
        existing.publication_status = status
        return
    db.add(
        Translation(
            passage_id=passage_id,
            edition_id=edition_id,
            language="en",
            translator=translator,
            text=text,
            kind=kind,
            publication_status=status,
        )
    )


def _ensure_interpretation(db: Session, item: dict, status: str) -> None:
    existing = db.scalar(select(Interpretation).where(Interpretation.passage_id == item["id"], Interpretation.kind == "simple_meaning"))
    body = item["drew"]
    if existing:
        existing.body = body
        existing.publication_status = status
        return
    db.add(
        Interpretation(
            passage_id=item["id"],
            language="en",
            kind="simple_meaning",
            body=body,
            source_kind="translation",
            provenance="W. H. Drew / John Lazarus public-domain prose, used as plain meaning",
            publication_status=status,
        )
    )
    for kind, key, source_kind in [
        ("context", "context", "editorial"),
        ("relevance", "relevance", "editorial"),
        ("reflection", "reflection", "editorial"),
        ("action", "action", "editorial"),
        ("expressions", "expressions", "editorial"),
    ]:
        db.add(
            Interpretation(
                passage_id=item["id"],
                language="en",
                kind=kind,
                body=item["editorial"][key],
                source_kind=source_kind,
                provenance="World Wisdom original editorial note, chapter-scoped",
                publication_status=status,
            )
        )


def _ensure_card(db: Session, item: dict, status: str) -> None:
    card_id = f"card.{item['id']}"
    card = db.get(ContentCard, card_id)
    if card:
        card.publication_status = status
        card.background_image = item["background_image"]
        return
    db.add(
        ContentCard(
            id=card_id,
            passage_id=item["id"],
            background_image=item["background_image"],
            publication_status=status,
            feed_rank=item["ordinal"],
        )
    )


def _ensure_topics(db: Session, item: dict) -> None:
    for topic_id in item["topics"]:
        exists = db.scalar(
            select(PassageTopic).where(PassageTopic.passage_id == item["id"], PassageTopic.topic_id == topic_id)
        )
        if not exists:
            db.add(PassageTopic(passage_id=item["id"], topic_id=topic_id))


def _ensure_audio(db: Session, passage_id: str, status: str) -> None:
    exists = db.scalar(select(AudioAsset).where(AudioAsset.passage_id == passage_id, AudioAsset.language == "ta"))
    if exists:
        return
    db.add(
        AudioAsset(
            passage_id=passage_id,
            language="ta",
            voice="device-tts",
            uri=None,
            license_note="Narration is generated on device from published text. No third-party audio is copied.",
            publication_status=status,
        )
    )


def _ensure_relations(db: Session) -> None:
    passages = db.scalars(select(Passage).where(Passage.work_id == "work.thirukkural").order_by(Passage.ordinal)).all()
    by_chapter: dict[str, list[Passage]] = {}
    for passage in passages:
        by_chapter.setdefault(passage.chapter_id, []).append(passage)
    for group in by_chapter.values():
        for left, right in zip(group, group[1:]):
            exists = db.scalar(
                select(PassageRelation).where(
                    PassageRelation.from_passage_id == left.id,
                    PassageRelation.to_passage_id == right.id,
                    PassageRelation.relation_type == "same_chapter_next",
                )
            )
            if not exists:
                db.add(
                    PassageRelation(
                        from_passage_id=left.id,
                        to_passage_id=right.id,
                        relation_type="same_chapter_next",
                    )
                )


def catalog_unpublished_works(db: Session, catalog_path: Path) -> int:
    data = json.loads(catalog_path.read_text(encoding="utf-8"))
    added = 0
    for item in data["works"]:
        if db.get(Work, item["id"]):
            continue
        db.add(
            Work(
                id=item["id"],
                slug=item["slug"],
                title=item["title"],
                author=item["author"],
                original_language=item["original_language"][:16],
                publication_status="catalogued",
                summary=item["rights_note"],
            )
        )
        added += 1
    db.commit()
    return added
