# AI Nature Observer - Agent Instructions

## 1. Project Context

Build an AI-powered nature observation platform.

Primary goal:
Create a production-minded AI application that demonstrates:
- LLM integration
- Multimodal image analysis
- Structured outputs
- Human-in-the-loop workflows
- Model evaluation
- Reliable backend engineering

MVP focuses on plant image observation.

## 2. Architecture Rules

- Frontend: Next.js + TypeScript.
- Backend: Python + FastAPI.
- Database: PostgreSQL.
- ORM: SQLAlchemy 2.x.
- Migrations: Alembic.
- AI: Provider abstraction.
- API: REST with version prefix /api/v1.

Frontend must never call the LLM provider directly.

All model API keys must remain on the server.

## 3. Engineering Rules

- Prefer simple and maintainable implementations.
- Avoid unnecessary abstractions.
- Use strict TypeScript.
- Use Pydantic for backend validation.
- Use Zod for frontend validation.
- Keep business logic out of API route handlers.
- Use database migrations for schema changes.
- Use dependency injection for external services.
- Do not silently swallow exceptions.
- Never commit secrets.

## 4. AI Rules

- Model outputs are hypotheses, not ground truth.
- Never treat model confidence as calibrated probability.
- Preserve original model outputs.
- Preserve user corrections independently.
- Validate every structured output.
- Record model and prompt versions.
- Provide explicit failure states.
- Do not fabricate observations.
- Distinguish observed facts from inferred conclusions.

## 5. Testing Rules

Every feature must include relevant tests.

Backend:
- pytest
- API integration tests
- Service unit tests

Frontend:
- Vitest
- Component tests

End-to-end:
- Playwright

AI:
- Schema validation tests
- Mock provider tests
- Evaluation dataset tests

Tests must not require paid model API calls by default.

## 6. Documentation Rules

Update relevant documentation when changing:
- Architecture
- Database schema
- API contracts
- AI prompts
- Model evaluation
- Product behavior

Document important design decisions in docs/product-decisions.md.

Document known model failures in docs/failure-cases.md.

## 7. Development Workflow

Before implementing:
1. Read this file.
2. Read PROJECT_SPEC.md.
3. Inspect the existing code.
4. Identify impacted modules.
5. Write an implementation plan for complex changes.

After implementing:
1. Run relevant tests.
2. Run type checks.
3. Run lint.
4. Check database migrations.
5. Update documentation.
6. Report completed work and known limitations.

Never claim a test passed unless it was actually executed.
