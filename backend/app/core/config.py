"""Application settings loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the educational API."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI Acceleration Gap API"
    app_version: str = "0.3.0"
    environment: Literal["development", "test", "production"] = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    # Database — SQLite for local/dev; PostgreSQL in Docker/production
    database_url: str = Field(
        default="sqlite:///./acceleration_gap.db",
        description="SQLAlchemy database URL",
    )

    # CORS — comma-separated origins, or * for local exploration
    cors_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:3000,https://ai-eos.it,https://www.ai-eos.it"
    )

    # Public URL hints (used in OpenAPI / deployment docs)
    public_api_base: str = ""
    # Browser-facing prefix; edge nginx strips this before the frontend container.
    root_path: str = ""  # e.g. /research/ai-acceleration-gap

    log_level: str = "INFO"

    # Public site is read-only: paper presets loadable; no user saves.
    # Explicit ALLOW_SCENARIO_WRITES wins; else READ_ONLY=true forces off;
    # else production defaults to read-only, development/test stay writable.
    allow_scenario_writes: bool | None = None
    read_only: bool | None = None

    # Live GitHub PR fetch (optional token raises rate limits)
    github_token: str = ""
    allow_github_live_fetch: bool = True
    github_rate_limit_per_minute: int = 10

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _strip_origins(cls, value: object) -> object:
        if isinstance(value, list):
            return ",".join(str(v) for v in value)
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    @property
    def scenario_writes_allowed(self) -> bool:
        if self.allow_scenario_writes is not None:
            return bool(self.allow_scenario_writes)
        if self.read_only is True:
            return False
        if self.read_only is False:
            return True
        return self.environment != "production"

    @property
    def github_live_fetch_allowed(self) -> bool:
        return bool(self.allow_github_live_fetch)


@lru_cache
def get_settings() -> Settings:
    return Settings()
