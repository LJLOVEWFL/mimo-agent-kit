"""Configuration management for MiMo Agent Kit."""

from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


class MiMoConfig(BaseModel):
    api_key: str = Field(default_factory=lambda: os.getenv("MIMO_API_KEY", ""))
    base_url: str = Field(
        default_factory=lambda: os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1")
    )
    model: str = Field(default_factory=lambda: os.getenv("MIMO_MODEL", "mimo-v2.5"))
    max_tokens: int = 4096
    temperature: float = 0.7
    max_retries: int = 3
    timeout: float = 60.0
    log_level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))

    def validate_api_key(self) -> None:
        if not self.api_key:
            raise ValueError(
                "MIMO_API_KEY is not set. "
                "Set it via environment variable or .env file."
            )


def load_config() -> MiMoConfig:
    config = MiMoConfig()
    config.validate_api_key()
    return config
