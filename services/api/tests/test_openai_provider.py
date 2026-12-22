import asyncio
import json

import httpx
import pytest

from app.ai.providers.base import ImageInput, ProviderError
from app.ai.providers.openai import OpenAIProvider


def test_responses_provider_sends_image_schema_and_parses_output() -> None:
    expected = {
        "summary": "A green leaf is visible.",
        "observed_features": [
            {"feature": "color", "value": "green", "evidence": "Visible green surface"}
        ],
        "hypotheses": [],
        "uncertainties": ["Species cannot be determined from this image."],
        "suggested_actions": ["Add a closer image."],
        "needs_human_review": True,
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/responses"
        assert request.headers["authorization"] == "Bearer test-key"
        payload = json.loads(request.content)
        assert payload["store"] is False
        assert payload["input"][0]["content"][0] == {
            "type": "input_text",
            "text": "Analyze the image",
        }
        assert payload["input"][0]["content"][1]["type"] == "input_image"
        assert payload["input"][0]["content"][1]["image_url"].startswith(
            "data:image/png;base64,"
        )
        schema = payload["text"]["format"]["schema"]
        assert set(schema["required"]) == set(schema["properties"])
        assert schema["additionalProperties"] is False
        assert schema["$defs"]["ObservedFeature"]["additionalProperties"] is False
        return httpx.Response(
            200,
            json={
                "status": "completed",
                "model": "gpt-6-sol",
                "output": [
                    {"type": "reasoning", "summary": []},
                    {
                        "type": "message",
                        "content": [{"type": "output_text", "text": json.dumps(expected)}],
                    },
                ],
                "usage": {"input_tokens": 12, "output_tokens": 34},
            },
        )

    provider = OpenAIProvider(
        api_key="test-key",
        model_name="gpt-6-sol",
        base_url="http://localhost:15721",
        wire_api="responses",
        transport=httpx.MockTransport(handler),
    )
    result = asyncio.run(
        provider.analyze([ImageInput(mime_type="image/png", data=b"test")], "Analyze the image")
    )
    assert json.loads(result.content) == expected
    assert (result.input_tokens, result.output_tokens) == (12, 34)


def test_responses_provider_reports_upstream_error_code() -> None:
    provider = OpenAIProvider(
        api_key="test-key",
        model_name="gpt-6-sol",
        wire_api="responses",
        max_retries=0,
        transport=httpx.MockTransport(
            lambda request: httpx.Response(401, json={"code": "INVALID_API_KEY"})
        ),
    )
    with pytest.raises(ProviderError) as error:
        asyncio.run(provider.analyze([], "Analyze the image"))
    assert error.value.code == "invalid_api_key"
