"""Application configuration and environment variables."""

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Discover .env file
# src/config.py -> src/ -> weekender/  (2 levels up)
ROOT = Path(__file__).resolve().parent.parent
ENV_CANDIDATES = [
    ROOT / ".env",
    ROOT / "backend" / ".env",
    Path(".env").resolve(),
]

ENV_PATH = None
for candidate in ENV_CANDIDATES:
    if candidate.exists():
        ENV_PATH = candidate
        break

if ENV_PATH:
    load_dotenv(ENV_PATH, override=True)


class Settings(BaseSettings):
    """Application settings loaded from environment."""

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH) if ENV_PATH else None,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    app_name: str = "40AI Legal Team"
    app_version: str = "0.1.0"
    debug: bool = False
    port: int = 8000
    host: str = "0.0.0.0"

    # Sarvam AI
    sarvam_api_key: str = ""
    sarvam_chat_model: str = "sarvam-105b"
    sarvam_chat_url: str = "https://api.sarvam.ai/v1/chat/completions"
    sarvam_timeout: int = 120

    # Firebase
    firebase_project_id: str = ""
    firebase_storage_bucket: str = ""
    firebase_credentials_path: str = ""

    # Document Processing
    max_file_size_mb: int = 50
    vision_max_pages_per_job: int = 10
    supported_languages: list[str] = ["en", "hi", "ta", "te", "bn"]
    default_language: str = "en"

    # Agent Defaults
    agent_temperature: float = 0.1
    agent_max_tokens: int = 4096  # Sarvam starter tier limit
    min_confidence_threshold: float = 0.7

    # Cost/Latency Targets
    target_cost_per_doc_usd: float = 0.10
    target_latency_per_doc_sec: int = 60


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
