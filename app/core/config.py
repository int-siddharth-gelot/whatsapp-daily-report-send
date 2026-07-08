from functools import lru_cache
from typing import Any
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import os


class Settings(BaseSettings):

    # ==========================================================
    # APP CONFIG
    # ==========================================================
    APP_NAME: str = "CRON-JOB-FOR-DAILY-REPORT"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # ==========================================================
    # DATABASE CONFIG
    # ==========================================================
    DATABASE_URL: str
    DATABASE_POOL_MIN: int = 2
    DATABASE_POOL_MAX: int = 10

    # ==========================================================
    # REPORTS CONFIG
    # ==========================================================
    REPORTS_DIR: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "reports")
    )


    # ==========================================================
    # OPENWA / WHATSAPP CONFIG
    # ==========================================================
    OPENWA_URL: str = "http://localhost:2785"
    OPENWA_API_KEY: str = ""
    OPENWA_SESSION_ID: str = ""

    # ==========================================================
    # BASE URL (for public report links)
    # ==========================================================
    BASE_URL: str = ""

    # ==========================================================
    # VALIDATORS
    # ==========================================================
    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug(cls, value: Any) -> Any:
        if isinstance(value, str):
            normalized = value.strip().lower()

            if normalized in {"release", "prod", "production", "false", "0", "no", "off"}:
                return False

            if normalized in {"debug", "dev", "development", "true", "1", "yes", "on"}:
                return True

        return value

    # ==========================================================
    # Pydantic CONFIG
    # ==========================================================
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


# Create directory AFTER settings load (clean way)
def _ensure_reports_dir(path: str):
    os.makedirs(path, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    _ensure_reports_dir(settings.REPORTS_DIR)
    return settings


settings = get_settings()