from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = Field(default="development", alias="APP_ENV")
    api_prefix: str = Field(default="/api/v1", alias="APP_API_PREFIX")
    database_url: str | None = Field(default=None, alias="DATABASE_URL")
    media_storage_dir: Path = Field(
        default=Path(__file__).resolve().parents[4] / "var" / "media", alias="MEDIA_STORAGE_DIR"
    )

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[4] / ".env",
        extra="ignore",
        populate_by_name=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
