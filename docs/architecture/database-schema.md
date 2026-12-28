# Database schema

The Phase 1 schema is defined in `services/api/app/models.py` and created by Alembic revision `0001_initial`.

Published content tables: works, editions, licenses, chapters, passages, translations, interpretations, topics, passage_topics, passage_relations, content_cards, audio_assets, content_reviews.

Experience tables reserved for later phases: scenarios, scenario_choices, journeys, journey_steps, challenge_progress.

Private tables: user_profiles, user_preferences, reading_progress, bookmarks, journal_entries, referral_events.

Operations: feature_flags, experiments, audit_logs, ingestion_jobs, feedback.

Rollback: `alembic downgrade -1` drops the Phase 1 metadata. Content rollback without schema change is `POST /admin/rollback/thirukkural`.
