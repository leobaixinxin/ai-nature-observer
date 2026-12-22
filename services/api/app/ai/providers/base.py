from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ImageInput:
    mime_type: str
    data: bytes


@dataclass(frozen=True)
class ProviderResponse:
    content: str
    raw_response: dict | None
    model_name: str
    input_tokens: int | None = None
    output_tokens: int | None = None


class ProviderError(Exception):
    def __init__(self, code: str, message: str, *, raw_response: dict | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.raw_response = raw_response


class AIProvider(Protocol):
    name: str
    model_name: str

    async def analyze(self, images: Sequence[ImageInput], prompt: str) -> ProviderResponse:
        ...
