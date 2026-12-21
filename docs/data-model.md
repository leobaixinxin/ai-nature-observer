# Data Model

Phase 1 creates the five planned PostgreSQL tables through Alembic migration `0001_phase1`.

## Plant

`plants` stores the observation subject. `species` is reserved for a confirmed species and is not populated by an AI hypothesis. `archived_at` provides soft archive behavior; archived plants are excluded from the default list and cannot receive new observations.

## Observation

`observations` belongs to one plant and stores `observed_at`, `source` (`manual`, `camera`, or `import`), and an optional note. The `(plant_id, observed_at)` index supports a plant's chronological history.

## MediaAsset, AIAnalysis, and HumanReview

These tables establish the Phase 1 schema boundary for later phases. They retain media metadata, original AI results, and append-only human reviews. No business API for these entities is exposed yet.

All entities use UUID primary keys. Foreign keys use `RESTRICT` so historical observations cannot disappear through an accidental cascade.

## Phase 2 ownership and sessions

Migration `0002_phase2_ownership` adds `users`, `auth_sessions`, and `plants.owner_id`. Session rows store only a SHA-256 digest of the random cookie token and an expiry time. A plant's observations and media are accessible only to its owner. `owner_id` remains nullable during migration so existing Phase 1 plants can be claimed by the first account registered in local development; new plants always receive an owner.

Media files live outside the web public directory. `media_assets.storage_key` contains a generated basename, while `mime_type`, byte size, dimensions, checksum, and creation time remain queryable in PostgreSQL. Removing a media record precedes file cleanup so an interrupted cleanup cannot leave a database record pointing to a removed file.
