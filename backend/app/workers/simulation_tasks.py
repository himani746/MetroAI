"""
Simulation Celery tasks.

In single-worker deployments the asyncio simulation loop (simulation.py)
handles ticking. This Celery task provides a fallback for multi-worker
deployments where the asyncio loop may not be running in every worker.

The beat schedule runs every 30 seconds to refresh the Redis simulation
state in case the asyncio loop has stopped.
"""
import asyncio
import json
import random

from app.core.logging import get_logger
from app.workers.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(name="simulation.refresh_state", ignore_result=True)
def refresh_simulation_state():
    """
    Ensures simulation state exists in Redis.
    If the asyncio simulation loop is running, this is a no-op.
    If it has stopped, this re-seeds the state.
    """
    asyncio.run(_async_refresh())


async def _async_refresh():
    import redis.asyncio as aioredis
    from app.config import get_settings
    from app.websocket.simulation import (
        REDIS_SIM_KEY,
        _INITIAL_TRAINS,
        _to_ws_payload,
    )
    from app.websocket.broadcaster import publish_train_positions

    settings = get_settings()
    redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)

    try:
        raw = await redis_client.get(REDIS_SIM_KEY)
        if not raw:
            # Re-seed if state has expired
            trains = [dict(t) for t in _INITIAL_TRAINS]
            await redis_client.set(REDIS_SIM_KEY, json.dumps(trains), ex=3600)
            await publish_train_positions(redis_client, _to_ws_payload(trains))
            logger.info("Simulation state re-seeded by Celery task")
    finally:
        await redis_client.aclose()


# Beat schedule — runs every 30 seconds as a safety net
celery_app.conf.beat_schedule.update({
    "simulation-refresh": {
        "task": "simulation.refresh_state",
        "schedule": 30.0,
    },
})
