# Data Model

Phase 1 creates the five planned PostgreSQL tables through Alembic migration `0001_phase1`.

## Plant

`plants` stores the observation subject. `species` is reserved for a confirmed species and is not populated by an AI hypothesis. `archived_at` provides soft archive behavior; archived plants are excluded from the default list and cannot receive new observations.

## Observation

`observations` belongs to one plant and stores `observed_at`, `source` (`manual`, `camera`, or `import`), and an optional note. The `(plant_id, observed_at)` index supports a plant's chronological history.

## MediaAsset, AIAnalysis, and HumanReview

These tables establish the Phase 1 schema boundary for later phases. They retain media metadata, original AI results, and append-only human reviews. No business API for these entities is exposed yet.

All entities use UUID primary keys. Foreign keys use `RESTRICT` so historical observations cannot disappear through an accidental cascade.
