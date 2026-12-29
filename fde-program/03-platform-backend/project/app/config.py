"""All settings in one place, read from MERIDIAN_* environment variables (or a local .env file)."""
from __future__ import annotations

from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MERIDIAN_", env_file=".env", extra="ignore")

    env: Literal["dev", "prod"] = "dev"
    database_url: str = "sqlite:///meridian.db"
    jwt_secret: SecretStr = SecretStr("dev-only-jwt-secret-that-everyone-can-read")
    webhook_secret: SecretStr = SecretStr("dev-only-webhook-secret-everyone-can-read")
    token_minutes: int = 480
    cors_origins: list[str] = ["http://localhost:5173"]
    event_queue_url: str | None = None  # set it, and events also go to Amazon SQS
    cache_url: str | None = None  # set it, and all copies of this server share one cache (Module 11)
    relay_seconds: float = 0.2
    dashboard_dir: str | None = None  # set it, and this server also serves the Module 4 dashboard
    log_level: str = "INFO"

    @model_validator(mode="after")
    def refuse_demo_secrets_in_production(self):
        if self.env == "prod":
            for name in ("jwt_secret", "webhook_secret"):
                if getattr(self, name).get_secret_value().startswith("dev-only"):
                    raise ValueError(f"MERIDIAN_{name.upper()} still has its demo value. Set a real one.")
        return self
