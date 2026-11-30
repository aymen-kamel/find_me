"""Point d'entrée du worker : `arq findme_worker.main.WorkerSettings`.

Les jobs métier (index_photo, cluster_event, purge) arrivent aux étapes 6 et 8.
"""

from typing import Any, ClassVar

from arq.connections import RedisSettings
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    redis_url: str = "redis://localhost:6379/0"


async def ping(ctx: dict[str, Any], payload: str = "pong") -> str:
    """Job de diagnostic : vérifie que la chaîne API → Redis → worker fonctionne."""
    return payload


class WorkerSettings:
    functions: ClassVar[list[Any]] = [ping]
    redis_settings = RedisSettings.from_dsn(Settings().redis_url)
    max_tries = 3
