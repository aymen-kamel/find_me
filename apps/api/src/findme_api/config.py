from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration lue uniquement depuis l'environnement (jamais de secret dans le dépôt)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "local"
    database_url: str = "postgresql://findme:findme@localhost:5432/findme"
    redis_url: str = "redis://localhost:6379/0"
    enable_research_models: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
