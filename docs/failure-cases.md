# Known Failure Cases

# AI failure cases

Phase 3 records provider failures and invalid structured output in `ai_analyses` with an
explicit `failed` status and `error_code`. A deterministic mock covers these paths in the
automated tests. Add a concrete provider response here when a reproducible production model
failure is observed, together with its prompt or validation mitigation.
