# AI Design

No model provider is called in Phase 0. Future AI calls must remain behind a server-side provider abstraction, validate structured output with Pydantic, preserve raw model output, and separate observed facts from model hypotheses.
