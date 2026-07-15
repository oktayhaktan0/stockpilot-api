from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "StockPilot API"
    app_env: str = "development"
    database_url: str = "postgresql+asyncpg://stockpilot:stockpilot@localhost:5432/stockpilot"
    redis_url: str = "redis://localhost:6379/0"
    api_key: str = "local-development-key"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)


@lru_cache
def get_settings() -> Settings:
    return Settings()
