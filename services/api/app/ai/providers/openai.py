import asyncio
import base64
from collections.abc import Sequence
from typing import Literal

import httpx

from app.ai.providers.base import ImageInput, ProviderError, ProviderResponse
from app.ai.schemas.observation import ObservationAnalysis

WireAPI = Literal["chat_completions", "responses"]


def strict_output_schema() -> dict:
    """Keep Pydantic validation limits locally; send only supported schema keywords upstream."""
    schema = ObservationAnalysis.model_json_schema()

    def simplify(value: object) -> None:
        if isinstance(value, dict):
            for key in (
                "title",
                "default",
                "minLength",
                "maxLength",
                "minimum",
                "maximum",
                "minItems",
                "maxItems",
            ):
                value.pop(key, None)
            for nested in value.values():
                simplify(nested)
        elif isinstance(value, list):
            for nested in value:
                simplify(nested)

    simplify(schema)
    return schema


class OpenAIProvider:
    name = "openai"

    def __init__(
        self,
        api_key: str | None,
        model_name: str,
        base_url: str = "https://api.openai.com/v1",
        wire_api: WireAPI = "chat_completions",
        timeout_seconds: float = 60,
        max_retries: int = 2,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.api_key = api_key
        self.model_name = model_name
        self.base_url = base_url.rstrip("/")
        self.wire_api = wire_api
        self.timeout_seconds = timeout_seconds
        self.max_retries = max(0, max_retries)
        self.transport = transport

    async def analyze(self, images: Sequence[ImageInput], prompt: str) -> ProviderResponse:
        if not self.api_key:
            raise ProviderError("missing_api_key", "OPENAI_API_KEY is not configured")

        endpoint, payload = self._request(images, prompt)
        headers = {"Authorization": f"Bearer {self.api_key}"}
        response = None
        for attempt in range(self.max_retries + 1):
            try:
                async with httpx.AsyncClient(
                    timeout=self.timeout_seconds, transport=self.transport
                ) as client:
                    response = await client.post(
                        f"{self.base_url}/{endpoint}", json=payload, headers=headers
                    )
            except httpx.TimeoutException as exc:
                if attempt < self.max_retries:
                    await asyncio.sleep(0.2 * (2**attempt))
                    continue
                raise ProviderError("timeout", "OpenAI request timed out") from exc
            except httpx.HTTPError as exc:
                if attempt < self.max_retries:
                    await asyncio.sleep(0.2 * (2**attempt))
                    continue
                raise ProviderError("network_error", "OpenAI request failed") from exc
            if response.status_code not in {429, 500, 502, 503, 504} or attempt >= self.max_retries:
                break
            await asyncio.sleep(0.2 * (2**attempt))

        try:
            raw = response.json()
        except ValueError as exc:
            raise ProviderError(
                "invalid_provider_response", "Provider returned invalid JSON"
            ) from exc
        if not isinstance(raw, dict):
            raise ProviderError("invalid_provider_response", "Provider returned a non-object JSON")
        if response.is_error:
            error = raw.get("error") or raw
            code = error.get("code") if isinstance(error, dict) else None
            raise ProviderError(
                str(code or "provider_error").lower(),
                "Provider returned an error",
                raw_response=raw,
            )

        if self.wire_api == "responses":
            return self._parse_responses(raw)
        return self._parse_chat_completion(raw)

    def _request(self, images: Sequence[ImageInput], prompt: str) -> tuple[str, dict]:
        schema = strict_output_schema()
        if self.wire_api == "responses":
            content: list[dict] = [{"type": "input_text", "text": prompt}]
            for image in images:
                encoded = base64.b64encode(image.data).decode("ascii")
                content.append(
                    {
                        "type": "input_image",
                        "image_url": f"data:{image.mime_type};base64,{encoded}",
                    }
                )
            return "responses", {
                "model": self.model_name,
                "input": [{"role": "user", "content": content}],
                "text": {
                    "format": {
                        "type": "json_schema",
                        "name": "plant_observation_analysis",
                        "strict": True,
                        "schema": schema,
                    }
                },
                "store": False,
            }

        content = [{"type": "text", "text": prompt}]
        for image in images:
            encoded = base64.b64encode(image.data).decode("ascii")
            content.append(
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{image.mime_type};base64,{encoded}",
                        "detail": "auto",
                    },
                }
            )
        return "chat/completions", {
            "model": self.model_name,
            "messages": [{"role": "user", "content": content}],
            "temperature": 0,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "plant_observation_analysis",
                    "strict": True,
                    "schema": schema,
                },
            },
        }

    def _parse_responses(self, raw: dict) -> ProviderResponse:
        if raw.get("status") != "completed":
            raise ProviderError(
                "incomplete_response", "Provider did not complete the response", raw_response=raw
            )
        output = raw.get("output")
        if not isinstance(output, list):
            raise ProviderError(
                "invalid_provider_response", "Provider response has no output", raw_response=raw
            )
        content = "".join(
            part.get("text", "")
            for item in output
            if isinstance(item, dict) and item.get("type") == "message"
            for part in item.get("content", [])
            if isinstance(part, dict) and part.get("type") == "output_text"
        )
        if not content:
            raise ProviderError(
                "invalid_provider_response",
                "Provider response has no output text",
                raw_response=raw,
            )
        usage = raw.get("usage") or {}
        return ProviderResponse(
            content=content,
            raw_response=raw,
            model_name=str(raw.get("model") or self.model_name),
            input_tokens=usage.get("input_tokens"),
            output_tokens=usage.get("output_tokens"),
        )

    def _parse_chat_completion(self, raw: dict) -> ProviderResponse:
        try:
            message = raw["choices"][0]["message"]
            content = message["content"]
            if isinstance(content, list):
                content = "".join(
                    part.get("text", "") for part in content if isinstance(part, dict)
                )
            if not isinstance(content, str) or not content:
                raise KeyError("content")
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError(
                "invalid_provider_response",
                "Provider response did not contain model content",
                raw_response=raw,
            ) from exc
        usage = raw.get("usage") or {}
        return ProviderResponse(
            content=content,
            raw_response=raw,
            model_name=str(raw.get("model") or self.model_name),
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=usage.get("completion_tokens"),
        )
