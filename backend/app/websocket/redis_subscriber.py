"""
Redis pub/sub subscriber.

Runs as a long-lived asyncio background task started during app lifespan.
Subscribes to all WS Redis channels and forwards messages to the
ConnectionManager for broadcast to connected WebSocket clients.

This decouples publishers (services, workers) from WS connections:
publishers only need a Redis client, not knowledge of WS state.
"""
import asyncio

import redis.asyncio as aioredis

from app.config import get_settings
from app.core.logging import get_logger
from app.websocket.events import (
    CHANNEL_ALERTS,
    CHANNEL_DASHBOARD,
    CHANNEL_LIVE_TRAINS,
)
from app.websocket.manager import (
    CHANNEL_ALERTS as WS_ALERTS,
    CHANNEL_DASHBOARD as WS_DASHBOARD,
    CHANNEL_LIVE_TRAINS as WS_LIVE_TRAINS,
    manager,
)

logger = get_logger(__name__)
settings = get_settings()

# Maps Redis pub/sub channel name → WS manager channel name
_REDIS_TO_WS: dict[str, str] = {
    CHANNEL_LIVE_TRAINS: WS_LIVE_TRAINS,
    CHANNEL_ALERTS:      WS_ALERTS,
    CHANNEL_DASHBOARD:   WS_DASHBOARD,
}

_subscriber_task: asyncio.Task | None = None


async def _run_subscriber() -> None:
    """
    Connects a dedicated Redis client for pub/sub (cannot share with command client),
    subscribes to all channels, and forwards messages indefinitely.
    Reconnects automatically on connection loss.
    """
    while True:
        try:
            redis_client = aioredis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True,
            )
            pubsub = redis_client.pubsub()
            await pubsub.subscribe(*_REDIS_TO_WS.keys())
            logger.info("Redis subscriber connected, listening on %s", list(_REDIS_TO_WS.keys()))

            async for message in pubsub.listen():
                if message["type"] != "message":
                    continue
                redis_channel: str = message["channel"]
                ws_channel = _REDIS_TO_WS.get(redis_channel)
                if ws_channel and manager.connection_count(ws_channel) > 0:
                    await manager.broadcast(ws_channel, message["data"])

        except asyncio.CancelledError:
            logger.info("Redis subscriber task cancelled")
            break
        except Exception as e:
            logger.error("Redis subscriber error: %s — reconnecting in 2s", e)
            await asyncio.sleep(2)
        finally:
            try:
                await redis_client.aclose()
            except Exception:
                pass


def start_subscriber() -> None:
    """Launches the subscriber as a background asyncio task. Called from lifespan."""
    global _subscriber_task
    _subscriber_task = asyncio.create_task(_run_subscriber())
    logger.info("Redis pub/sub subscriber task started")


def stop_subscriber() -> None:
    """Cancels the subscriber task. Called from lifespan shutdown."""
    global _subscriber_task
    if _subscriber_task and not _subscriber_task.done():
        _subscriber_task.cancel()
        logger.info("Redis pub/sub subscriber task stopped")
