# System architecture

World Wisdom is a modular monolith. Clients share one FastAPI backend, one PostgreSQL database, and one Redis cache.

## Runtime

- Flutter clients (iOS, Android, and Flutter web for engineering checks)
- Next.js consumer web with server-rendered public teaching pages
- Next.js administration portal
- FastAPI API
- Content ingestion package
- Background worker

## Phase 1 slice

Approved Thirukkural source → rights-checked ingestion → PostgreSQL → `/v1/feed` and `/v1/passages/{id}/study` → web and Flutter readers → bookmark and public share page.

## Boundaries for later extraction

- Identity
- Catalog and ingestion
- Feed and library
- Study and search
- Personalization
- Companion / RAG
- Media

Live AI is behind environment configuration and is not required to render feed cards.
