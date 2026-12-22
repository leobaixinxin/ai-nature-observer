# AI Design

AI calls remain behind a server-side provider abstraction, validate structured output with
Pydantic, preserve raw model output, and separate observed facts from model hypotheses.

Phase 3 uses `MockProvider` by default for local development and tests. `OpenAIProvider`
uses the server-side key and sends image bytes as data URLs with a strict JSON schema. The
analysis service records provider, model, prompt version, latency, token counts, raw response,
and an explicit failure code. Invalid model output is persisted as `failed` and never exposed
as a successful result.

The OpenAI adapter supports Chat Completions and Responses through `AI_WIRE_API`. Responses
requests send `input_text` and `input_image` items and request a strict JSON schema. Schema
keywords that the upstream structured output format does not support are removed from the
request schema; the complete Pydantic constraints still validate the returned content.
For local cc-switch use, the API calls its active local route and cc-switch applies the
provider credentials. The app does not copy the upstream key into its own configuration.
