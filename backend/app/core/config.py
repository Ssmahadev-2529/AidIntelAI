"""Application configuration using Pydantic Settings and environment variables."""

import os
import secrets
from pathlib import Path
from typing import List, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AIDINTEL_",
        env_file=".env",
        extra="ignore",
    )

    app_name: str = "AIDINTEL – Global Development Aid Intelligence API"
    app_version: str = "1.0.0"
    base_dir: Path = PROJECT_ROOT
    cors_origins: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    cors_origin_regex: Optional[str] = r"https://.*\.vercel\.app"
    aligned_start_year: int = 2015
    aligned_end_year: int = 2026
    min_valid_year: int = 1990
    max_valid_year: int = 2055

    # Database & auth settings (supports AIDINTEL_DATABASE_URL, cloud DATABASE_URL, or portable SQLite fallback)
    database_url: Optional[str] = None
    jwt_secret_key: str = Field(default_factory=lambda: secrets.token_urlsafe(48))
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
    bootstrap_admin_secret: Optional[str] = None

    @property
    def resolved_database_url(self) -> str:
        raw = self.database_url or os.environ.get("DATABASE_URL")
        if not raw:
            return f"sqlite:///{(self.base_dir / 'backend' / 'aidintel_meta.db').as_posix()}"
        raw = raw.strip()
        if raw.startswith("postgres://"):
            return "postgresql+psycopg://" + raw[len("postgres://") :]
        if raw.startswith("postgresql://"):
            return "postgresql+psycopg://" + raw[len("postgresql://") :]
        return raw

    @property
    def processed_dir(self) -> Path:
        return self.base_dir / "processed"

    @property
    def output_dir(self) -> Path:
        return self.base_dir / "output"

    @property
    def reports_dir(self) -> Path:
        return self.base_dir / "reports"


settings = Settings()
