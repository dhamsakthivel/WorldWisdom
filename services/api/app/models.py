from __future__ import annotations

import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def uid() -> uuid.UUID:
    return uuid.uuid4()


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class License(Base, TimestampMixin):
    __tablename__ = "licenses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    code: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    url: Mapped[str | None] = mapped_column(String(500))
    redistribution_rights: Mapped[str] = mapped_column(String(80), default="unknown")
    attribution_requirements: Mapped[str | None] = mapped_column(Text)
    adaptation_permissions: Mapped[str | None] = mapped_column(Text)
    ai_processing_permissions: Mapped[str | None] = mapped_column(Text)
    geographic_restrictions: Mapped[str | None] = mapped_column(Text)


class Work(Base, TimestampMixin):
    __tablename__ = "works"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    title: Mapped[str] = mapped_column(String(300))
    title_original: Mapped[str | None] = mapped_column(String(300))
    author: Mapped[str | None] = mapped_column(String(300))
    original_language: Mapped[str] = mapped_column(String(16))
    tradition: Mapped[str | None] = mapped_column(String(120))
    publication_status: Mapped[str] = mapped_column(String(40), default="catalogued")
    summary: Mapped[str | None] = mapped_column(Text)

    editions: Mapped[list[Edition]] = relationship(back_populates="work")
    chapters: Mapped[list[Chapter]] = relationship(back_populates="work")


class Edition(Base, TimestampMixin):
    __tablename__ = "editions"

    id: Mapped[str] = mapped_column(String(120), primary_key=True)
    work_id: Mapped[str] = mapped_column(ForeignKey("works.id"))
    license_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("licenses.id"))
    source_url: Mapped[str | None] = mapped_column(String(800))
    translator: Mapped[str | None] = mapped_column(String(300))
    edition_label: Mapped[str | None] = mapped_column(String(300))
    publication_year: Mapped[int | None] = mapped_column(Integer)
    language: Mapped[str] = mapped_column(String(16))
    public_domain_determination: Mapped[str | None] = mapped_column(Text)
    redistribution_rights: Mapped[str] = mapped_column(String(80), default="unknown")
    attribution_requirements: Mapped[str | None] = mapped_column(Text)
    adaptation_permissions: Mapped[str | None] = mapped_column(Text)
    ai_processing_permissions: Mapped[str | None] = mapped_column(Text)
    geographic_restrictions: Mapped[str | None] = mapped_column(Text)
    verification_status: Mapped[str] = mapped_column(String(40), default="unverified")
    version: Mapped[int] = mapped_column(Integer, default=1)
    immutable_source_hash: Mapped[str | None] = mapped_column(String(64))

    work: Mapped[Work] = relationship(back_populates="editions")


class Chapter(Base, TimestampMixin):
    __tablename__ = "chapters"
    __table_args__ = (UniqueConstraint("work_id", "stable_ref"),)

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    work_id: Mapped[str] = mapped_column(ForeignKey("works.id"))
    parent_id: Mapped[str | None] = mapped_column(ForeignKey("chapters.id"))
    number: Mapped[int] = mapped_column(Integer)
    stable_ref: Mapped[str] = mapped_column(String(80))
    title_original: Mapped[str | None] = mapped_column(String(300))
    title_en: Mapped[str | None] = mapped_column(String(300))
    division_label: Mapped[str | None] = mapped_column(String(120))

    work: Mapped[Work] = relationship(back_populates="chapters")
    passages: Mapped[list[Passage]] = relationship(back_populates="chapter")


class Passage(Base, TimestampMixin):
    __tablename__ = "passages"
    __table_args__ = (
        UniqueConstraint("work_id", "stable_ref"),
        Index("ix_passages_work_ordinal", "work_id", "ordinal"),
    )

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    work_id: Mapped[str] = mapped_column(ForeignKey("works.id"))
    edition_id: Mapped[str] = mapped_column(ForeignKey("editions.id"))
    chapter_id: Mapped[str] = mapped_column(ForeignKey("chapters.id"))
    ordinal: Mapped[int] = mapped_column(Integer)
    stable_ref: Mapped[str] = mapped_column(String(80))
    original_language: Mapped[str] = mapped_column(String(16))
    original_text: Mapped[str] = mapped_column(Text)
    original_lines: Mapped[dict | None] = mapped_column(JSONB)
    content_hash: Mapped[str] = mapped_column(String(64))
    publication_status: Mapped[str] = mapped_column(String(40), default="draft")
    version: Mapped[int] = mapped_column(Integer, default=1)
    embedding = mapped_column(Vector(384), nullable=True)

    chapter: Mapped[Chapter] = relationship(back_populates="passages")
    translations: Mapped[list[Translation]] = relationship(back_populates="passage")
    interpretations: Mapped[list[Interpretation]] = relationship(back_populates="passage")


class Translation(Base, TimestampMixin):
    __tablename__ = "translations"
    __table_args__ = (UniqueConstraint("passage_id", "edition_id", "language"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"))
    edition_id: Mapped[str] = mapped_column(ForeignKey("editions.id"))
    language: Mapped[str] = mapped_column(String(16))
    translator: Mapped[str | None] = mapped_column(String(300))
    text: Mapped[str] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(String(40), default="verse")
    publication_status: Mapped[str] = mapped_column(String(40), default="draft")

    passage: Mapped[Passage] = relationship(back_populates="translations")


class Interpretation(Base, TimestampMixin):
    __tablename__ = "interpretations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"))
    language: Mapped[str] = mapped_column(String(16))
    kind: Mapped[str] = mapped_column(String(40))
    body: Mapped[str] = mapped_column(Text)
    source_kind: Mapped[str] = mapped_column(String(40))
    provenance: Mapped[str | None] = mapped_column(Text)
    publication_status: Mapped[str] = mapped_column(String(40), default="draft")

    passage: Mapped[Passage] = relationship(back_populates="interpretations")


class Topic(Base, TimestampMixin):
    __tablename__ = "topics"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    name_en: Mapped[str] = mapped_column(String(120))
    name_ta: Mapped[str | None] = mapped_column(String(120))
    name_hi: Mapped[str | None] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text)


class PassageTopic(Base):
    __tablename__ = "passage_topics"
    __table_args__ = (UniqueConstraint("passage_id", "topic_id"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"))
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"))
    weight: Mapped[int] = mapped_column(Integer, default=1)


class PassageRelation(Base):
    __tablename__ = "passage_relations"
    __table_args__ = (UniqueConstraint("from_passage_id", "to_passage_id", "relation_type"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    from_passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"))
    to_passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"))
    relation_type: Mapped[str] = mapped_column(String(40))


class ContentCard(Base, TimestampMixin):
    __tablename__ = "content_cards"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"), unique=True)
    background_image: Mapped[str | None] = mapped_column(String(300))
    visual_payload: Mapped[dict | None] = mapped_column(JSONB)
    publication_status: Mapped[str] = mapped_column(String(40), default="draft")
    feed_rank: Mapped[int] = mapped_column(Integer, default=0)


class AudioAsset(Base, TimestampMixin):
    __tablename__ = "audio_assets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"))
    language: Mapped[str] = mapped_column(String(16))
    voice: Mapped[str] = mapped_column(String(80), default="device-tts")
    uri: Mapped[str | None] = mapped_column(String(500))
    license_note: Mapped[str | None] = mapped_column(Text)
    publication_status: Mapped[str] = mapped_column(String(40), default="draft")


class Scenario(Base, TimestampMixin):
    __tablename__ = "scenarios"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    category: Mapped[str] = mapped_column(String(80))
    title: Mapped[str] = mapped_column(String(300))
    body: Mapped[str] = mapped_column(Text)
    illustration: Mapped[str | None] = mapped_column(String(300))
    publication_status: Mapped[str] = mapped_column(String(40), default="draft")


class ScenarioChoice(Base, TimestampMixin):
    __tablename__ = "scenario_choices"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    scenario_id: Mapped[str] = mapped_column(ForeignKey("scenarios.id"))
    label: Mapped[str] = mapped_column(String(300))
    consequence: Mapped[str] = mapped_column(Text)
    wisdom_refs: Mapped[dict | None] = mapped_column(JSONB)


class Journey(Base, TimestampMixin):
    __tablename__ = "journeys"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    title: Mapped[str] = mapped_column(String(300))
    days: Mapped[int] = mapped_column(Integer)
    premium: Mapped[bool] = mapped_column(Boolean, default=False)
    publication_status: Mapped[str] = mapped_column(String(40), default="draft")


class JourneyStep(Base, TimestampMixin):
    __tablename__ = "journey_steps"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    journey_id: Mapped[str] = mapped_column(ForeignKey("journeys.id"))
    day_number: Mapped[int] = mapped_column(Integer)
    passage_id: Mapped[str | None] = mapped_column(ForeignKey("passages.id"))
    prompt: Mapped[str] = mapped_column(Text)


class ContentReview(Base, TimestampMixin):
    __tablename__ = "content_reviews"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    entity_type: Mapped[str] = mapped_column(String(40))
    entity_id: Mapped[str] = mapped_column(String(80))
    reviewer_role: Mapped[str] = mapped_column(String(40))
    decision: Mapped[str] = mapped_column(String(40))
    notes: Mapped[str | None] = mapped_column(Text)


class UserProfile(Base, TimestampMixin):
    __tablename__ = "user_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    firebase_uid: Mapped[str | None] = mapped_column(String(128), unique=True)
    is_guest: Mapped[bool] = mapped_column(Boolean, default=True)
    display_name: Mapped[str | None] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(40), default="reader")
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class UserPreference(Base, TimestampMixin):
    __tablename__ = "user_preferences"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_profiles.id"), primary_key=True)
    language: Mapped[str] = mapped_column(String(16), default="en")
    translation_edition: Mapped[str] = mapped_column(String(120), default="edition.thirukkural.en.pope1886")
    feed_mode: Mapped[str] = mapped_column(String(40), default="personalized")
    personalization_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    interests: Mapped[dict | None] = mapped_column(JSONB)
    traditions: Mapped[dict | None] = mapped_column(JSONB)
    analytics_consent: Mapped[bool] = mapped_column(Boolean, default=False)
    theme: Mapped[str] = mapped_column(String(16), default="system")


class ReadingProgress(Base, TimestampMixin):
    __tablename__ = "reading_progress"
    __table_args__ = (UniqueConstraint("user_id", "work_id"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_profiles.id"))
    work_id: Mapped[str] = mapped_column(ForeignKey("works.id"))
    passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"))
    ordinal: Mapped[int] = mapped_column(Integer)


class Bookmark(Base, TimestampMixin):
    __tablename__ = "bookmarks"
    __table_args__ = (UniqueConstraint("user_id", "passage_id"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_profiles.id"))
    passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"))


class JournalEntry(Base, TimestampMixin):
    __tablename__ = "journal_entries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_profiles.id"))
    passage_id: Mapped[str | None] = mapped_column(ForeignKey("passages.id"))
    body: Mapped[str] = mapped_column(Text)
    training_consent: Mapped[bool] = mapped_column(Boolean, default=False)


class ChallengeProgress(Base, TimestampMixin):
    __tablename__ = "challenge_progress"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_profiles.id"))
    journey_id: Mapped[str] = mapped_column(ForeignKey("journeys.id"))
    completed_steps: Mapped[int] = mapped_column(Integer, default=0)


class ReferralEvent(Base, TimestampMixin):
    __tablename__ = "referral_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    referrer_code: Mapped[str] = mapped_column(String(40))
    landing_path: Mapped[str] = mapped_column(String(300))
    privacy_preserving_id: Mapped[str] = mapped_column(String(80))


class FeatureFlag(Base, TimestampMixin):
    __tablename__ = "feature_flags"

    key: Mapped[str] = mapped_column(String(80), primary_key=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    description: Mapped[str | None] = mapped_column(Text)


class Experiment(Base, TimestampMixin):
    __tablename__ = "experiments"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(40), default="draft")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    actor_id: Mapped[str | None] = mapped_column(String(80))
    action: Mapped[str] = mapped_column(String(80))
    entity_type: Mapped[str] = mapped_column(String(40))
    entity_id: Mapped[str] = mapped_column(String(80))
    details: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Feedback(Base, TimestampMixin):
    __tablename__ = "feedback"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_profiles.id"))
    passage_id: Mapped[str] = mapped_column(ForeignKey("passages.id"))
    helpful: Mapped[bool] = mapped_column(Boolean, default=True)


class IngestionJob(Base, TimestampMixin):
    __tablename__ = "ingestion_jobs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    source_id: Mapped[str] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(40), default="queued")
    step: Mapped[str] = mapped_column(String(80), default="register")
    report: Mapped[dict | None] = mapped_column(JSONB)
