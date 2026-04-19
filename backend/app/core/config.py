from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="小红书美妆分析平台", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    api_prefix: str = "/api"
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5174", "http://127.0.0.1:5174"],
        alias="APP_CORS_ORIGINS",
    )
    database_path: str = Field(default="../database/xhs_analytics.sqlite3", alias="APP_DATABASE_PATH")
    admin_username: str = Field(default="admin", alias="APP_ADMIN_USERNAME")
    admin_password: str | None = Field(default="admin123", alias="APP_ADMIN_PASSWORD")
    admin_password_hash: str | None = Field(default=None, alias="APP_ADMIN_PASSWORD_HASH")
    jwt_secret: str = Field(default="change-this-secret-in-production", alias="APP_JWT_SECRET")
    access_token_expires_minutes: int = Field(default=480, alias="APP_ACCESS_TOKEN_EXPIRES_MINUTES")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, list):
            return value
        return [item.strip() for item in value.split(",") if item.strip()]

    @property
    def resolved_database_path(self) -> Path:
        raw_path = Path(self.database_path)
        if raw_path.is_absolute():
            return raw_path
        return (BACKEND_DIR / raw_path).resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
