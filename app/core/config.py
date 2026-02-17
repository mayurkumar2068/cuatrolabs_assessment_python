"""Application configuration with validation."""
import os
from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_database_url() -> str:
    """Build database URL from env vars for local PostgreSQL."""
    user = os.getenv("PGUSER") or os.getenv("USER") or "postgres"
    password = os.getenv("PGPASSWORD", "")
    host = os.getenv("PGHOST") or "localhost"
    port = os.getenv("PGPORT") or "5432"
    db = os.getenv("PGDATABASE") or "cuatrolabs_booking"
    auth = f"{user}:{password}@" if password else f"{user}@"
    return f"postgresql://{auth}{host}:{port}/{db}"


class Settings(BaseSettings):
    """Environment-based application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_nested_delimiter="__",
    )

    port: int = 3000
    database_url: str = _default_database_url()
    environment: Literal["development", "staging", "production"] = "development"
    log_level: str = "INFO"

    @field_validator("log_level", mode="before")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v and v.upper() in allowed:
            return v.upper()
        return "INFO"


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance (immutable after load)."""
    return Settings()


settings = get_settings()
