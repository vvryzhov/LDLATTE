from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "WB Creator Analytics API"
    debug: bool = False
    database_url: str = "postgresql+asyncpg://postgres:postgres@postgres:5432/wb_analytics"
    database_url_sync: str = "postgresql+psycopg2://postgres:postgres@postgres:5432/wb_analytics"

    jwt_secret: str = "change-me-in-production-use-long-random-string"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "redis://redis:6379/1"
    celery_result_backend: str = "redis://redis:6379/2"

    cors_origins: str = "http://localhost:3000"

    google_sheets_credentials_json: str = ""
    google_sheets_spreadsheet_id: str = ""

    backend_internal_url: str = "http://backend:8000"
    bot_webhook_secret: str = ""
    bot_api_token: str = ""

    rate_limit_default: str = "100/minute"

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
