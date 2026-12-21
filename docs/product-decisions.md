# Product Decisions

## 2026-12-19: Phase 0 scope

Phase 0 establishes a runnable foundation only. Plant management, image uploads, LLM calls, human review, and evaluation workflows are explicitly deferred to later phases.

## 2026-12-19: Server-side model boundary

The web application calls the FastAPI API rather than a model provider directly. This keeps provider credentials on the server and gives the product one place to validate model outputs, record failures, and apply authorization later.

## 2026-12-19: PostgreSQL through Compose

PostgreSQL runs as a Compose service with a health check and a named volume. The API reads its connection string from environment configuration; no credentials are committed to the repository.
