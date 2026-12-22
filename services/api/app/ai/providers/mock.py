import json
from collections.abc import Sequence

from app.ai.providers.base import ImageInput, ProviderResponse
from app.ai.schemas.observation import ObservationAnalysis


class MockProvider:
    """Deterministic provider used by tests and local development."""

    name = "mock"

    def __init__(
        self, output: ObservationAnalysis | dict | None = None, model_name: str = "mock-v1"
    ):
        self.model_name = model_name
        self.output = output or ObservationAnalysis(
            summary="A plant image was received for observation.",
            observed_features=[],
            hypotheses=[],
            uncertainties=["Mock provider does not identify species."],
            suggested_actions=["Review the image and add another angle if needed."],
            needs_human_review=True,
        )

    async def analyze(self, images: Sequence[ImageInput], prompt: str) -> ProviderResponse:
        del images, prompt
        output = (
            self.output.model_dump()
            if isinstance(self.output, ObservationAnalysis)
            else self.output
        )
        return ProviderResponse(
            content=json.dumps(output, ensure_ascii=False),
            raw_response={"provider": self.name, "model": self.model_name, "mock": True},
            model_name=self.model_name,
        )
