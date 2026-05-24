"""
WebSocket channel handlers.

Each handler manages the full lifecycle for one channel:
  1. Auth + connect via ConnectionManager
  2. Send initial state snapshot (live-trains only)
  3. Run heartbeat loop while waiting for client disconnect
  4. Clean up on disconnect or error

The server pushes data via Redis pub/sub → ConnectionManager.broadcast().
Handlers only need to keep the connection alive and handle pings.
"""
import asyncio
import json

import redis.asyncio as aioredis
from fastapi import WebSocket, WebSocketDisconnect

from app.core.logging import get_logger
from app.websocket.events import (
    HEARTBEAT_INTERVAL_SECONDS,
    HeartbeatEvent,
    TrainPositionData,
    TrainPositionsEvent,
)
from app.websocket.manager import (
    CHANNEL_ALERTS,
    CHANNEL_DASHBOARD,
    CHANNEL_LIVE_TRAINS,
    manager,
)
from app.websocket.simulation import REDIS_SIM_KEY, _to_ws_payload

logger = get_logger(__name__)


async def _heartbeat_loop(websocket: WebSocket, channel: str) -> None:
    """
    Sends a heartbeat ping every HEARTBEAT_INTERVAL_SECONDS.
    Exits when the connection closes or is cancelled.
    """
    try:
        while True:
            await asyncio.sleep(HEARTBEAT_INTERVAL_SECONDS)
            await websocket.send_text(HeartbeatEvent().model_dump_json())
    except (WebSocketDisconnect, Exception):
        pass


async def _receive_loop(websocket: WebSocket) -> None:
    """
    Drains incoming client messages.
    Clients may send pings; we discard them — server is push-only.
    Exits when the connection closes.
    """
    try:
        while True:
            await websocket.receive_text()
    except (WebSocketDisconnect, Exception):
        pass


async def handle_live_trains(
    websocket: WebSocket,
    token: str | None,
    redis: aioredis.Redis,
) -> None:
    """
    /ws/live-trains handler.
    Public channel — no auth required.
    Sends an immediate snapshot of current train state on connect,
    then relies on Redis pub/sub for subsequent 500ms updates.
    """
    connected = await manager.connect(websocket, CHANNEL_LIVE_TRAINS, token)
    if not connected:
        return

    # Send immediate snapshot so the map renders before the first tick
    try:
        raw = await redis.get(REDIS_SIM_KEY)
        if raw:
            trains = json.loads(raw)
            snapshot = TrainPositionsEvent(data=[TrainPositionData(**t) for t in _to_ws_payload(trains)])
            await websocket.send_text(snapshot.model_dump_json())
    except Exception as e:
        logger.debug("Could not send initial snapshot: %s", e)

    try:
        heartbeat = asyncio.create_task(_heartbeat_loop(websocket, CHANNEL_LIVE_TRAINS))
        await _receive_loop(websocket)
    finally:
        heartbeat.cancel()
        await manager.disconnect(websocket, CHANNEL_LIVE_TRAINS)


async def handle_alerts(
    websocket: WebSocket,
    token: str | None,
) -> None:
    """
    /ws/alerts handler.
    Public channel — no auth required.
    Purely event-driven: alerts are pushed when created/resolved.
    """
    connected = await manager.connect(websocket, CHANNEL_ALERTS, token)
    if not connected:
        return

    try:
        heartbeat = asyncio.create_task(_heartbeat_loop(websocket, CHANNEL_ALERTS))
        await _receive_loop(websocket)
    finally:
        heartbeat.cancel()
        await manager.disconnect(websocket, CHANNEL_ALERTS)


async def handle_dashboard(
    websocket: WebSocket,
    token: str | None,
) -> None:
    """
    /ws/dashboard handler.
    Admin-only channel — JWT with role=admin required.
    Receives forecast completions, headway approvals/rejections, system alerts.
    """
    connected = await manager.connect(websocket, CHANNEL_DASHBOARD, token)
    if not connected:
        return

    try:
        heartbeat = asyncio.create_task(_heartbeat_loop(websocket, CHANNEL_DASHBOARD))
        await _receive_loop(websocket)
    finally:
        heartbeat.cancel()
        await manager.disconnect(websocket, CHANNEL_DASHBOARD)
