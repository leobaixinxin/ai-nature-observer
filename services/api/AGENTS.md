# API Service Instructions

- Keep route handlers thin; put business logic in services.
- Use explicit Python type annotations and Pydantic models at API boundaries.
- Keep configuration in `app/core/config.py` and load secrets from environment variables.
- Keep database access behind the configured SQLAlchemy engine and future repository layer.
- Return explicit failure states and never swallow exceptions silently.
- Add API integration tests and service unit tests for new behavior.
