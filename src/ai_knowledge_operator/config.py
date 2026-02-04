"""Centralised application configuration via pydantic-settings.

All runtime parameters are read from environment variables (or a .env file
in development).  Validation happens at import time — a missing or
invalid value will crash the process before the first request is served.
"""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application-wide settings, populated from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # unknown env vars are silently ignored
    )

    # --- application ---------------------------------------------------------
    app_env: Literal["dev", "prod"] = "dev"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_debug: bool = True

    # --- LLM -------------------------------------------------------------
    # SecretStr: pydantic will never expose this value in repr / logs / JSON.
    openai_api_key: SecretStr = SecretStr("")
    llm_model: str = "gpt-4o-mini"  # default: cost-effective, capable model

    # --- derived helpers -----------------------------------------------------
    @property
    def is_production(self) -> bool:
        """True when the runtime environment is production."""
        return self.app_env == "prod"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached application settings singleton.

    Use as a FastAPI dependency::

        @app.get("/example")
        async def example(settings: Settings = Depends(get_settings)):
            ...
    """
    return Settings()
