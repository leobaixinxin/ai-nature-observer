from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = Field(default="development", alias="APP_ENV")
    api_prefix: str = Field(default="/api/v1", alias="APP_API_PREFIX")
    database_url: str | None = Field(default=None, alias="DATABASE_URL")
    media_storage_dir: Path = Field(
        default=Path(__file__).resolve().parents[4] / "var" / "media", alias="MEDIA_STORAGE_DIR"
    )
    ai_provider: str = Field(default="mock", alias="AI_PROVIDER")
    ai_model: str = Field(default="gpt-4o-mini", alias="AI_MODEL")
    ai_prompt_version: str = Field(default="plant-observation-v1", alias="AI_PROMPT_VERSION")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_base_url: str = Field(default="https://api.openai.com/v1", alias="OPENAI_BASE_URL")
    ai_wire_api: Literal["chat_completions", "responses"] = Field(
        default="chat_completions", alias="AI_WIRE_API"
    )
    ai_timeout_seconds: float = Field(default=60, alias="AI_TIMEOUT_SECONDS", gt=0, le=300)

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[4] / ".env",
        extra="ignore",
        populate_by_name=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
