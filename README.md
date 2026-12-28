# World Wisdom

Ancient Wisdom. Modern Life.

World Wisdom is a multilingual wisdom and personal-growth platform for iOS, Android, and web.

## Phase 1

The current release is a working Thirukkural vertical slice:

approved CC0 source → ingestion → PostgreSQL → shared API → web and Flutter feed → deep study → bookmark → public share page.

## Repository

- `apps/mobile` Flutter client
- `apps/web` Next.js consumer app
- `apps/admin` content administration portal
- `services/api` FastAPI modular monolith
- `services/content-ingestion` reusable ingestion engine
- `services/background-worker` job worker
- `packages/design-tokens` visual system
- `packages/localization` interface strings
- `data/sample-content/thirukkural` rights-recorded source files

## Local start

See `docs/deployment/local-development.md`.

Copy `.env.example` to `.env`. Never commit secrets.

## Content

The repository did not contain a master catalog at project start. A bibliographic catalog of foundational works is included without invented passages. Only Thirukkural is published in Phase 1.

## License of sample content

Thirukkural Tamil text and the included English translations are used from a CC0 / public-domain edition. See `data/sample-content/thirukkural/SOURCE.json`.
