from fastapi import APIRouter, Query, WebSocket

import redis.asyncio as aioredis

from app.config import get_settings
from app.websocket.handlers import handle_alerts, handle_dashboard, handle_live_trains

router = APIRouter(tags=["WebSocket"])
settings = get_settings()

# Shared Redis client for WS handlers (read-only simulation state)
_redis: aioredis.Redis | None = None


def _get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis


@router.websocket("/live-trains")
async def ws_live_trains(
    websocket: WebSocket,
    token: str | None = Query(default=None),
):
    """
    Live train positions — broadcast every 500ms.
    Auth: None (public channel).
    Token optional — ignored for this channel.
    """
    await handle_live_trains(websocket, token, _get_redis())


@router.websocket("/alerts")
async def ws_alerts(
    websocket: WebSocket,
    token: str | None = Query(default=None),
):
    """
    Real-time alert events — pushed on alert_created / alert_resolved.
    Auth: None (public channel).
    """
    await handle_alerts(websocket, token)


@router.websocket("/dashboard")
async def ws_dashboard(
    websocket: WebSocket,
    token: str | None = Query(default=None),
):
    """
    Admin dashboard events — forecast completions, headway decisions.
    Auth: Admin JWT required via ?token= query param.
    """
    await handle_dashboard(websocket, token)
