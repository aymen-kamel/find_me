import os

import pytest
from arq import create_pool
from arq.connections import RedisSettings
from arq.worker import Worker

from findme_worker.main import WorkerSettings, ping


async def test_ping_returns_payload() -> None:
    assert await ping({}, "hello") == "hello"


def test_ping_is_registered() -> None:
    assert ping in WorkerSettings.functions


@pytest.mark.integration
async def test_ping_round_trip_through_redis() -> None:
    settings = RedisSettings.from_dsn(os.environ.get("REDIS_URL", "redis://localhost:6379/0"))
    queue = "findme:test:ping"
    pool = await create_pool(settings, default_queue_name=queue)
    try:
        job = await pool.enqueue_job("ping", "round-trip")
        assert job is not None
        worker = Worker(functions=[ping], redis_settings=settings, queue_name=queue, burst=True)
        await worker.async_run()
        await worker.close()
        assert await job.result(timeout=5) == "round-trip"
    finally:
        await pool.aclose()
