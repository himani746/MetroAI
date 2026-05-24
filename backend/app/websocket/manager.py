import asyncio
from collections import defaultdict
from typing import Callable

from fastapi import WebSocket, WebSocketDisconnect
from jose import JWTError

from app.core.logging import get_logger
from app.core.security import decode_access_token
from app.websocket.events import (
    WS_CLOSE_AUTH,
    WS_CLOSE_FORBIDDEN,
    WS_CLOSE_NOT_FOUND,
    ConnectedEvent,
    ErrorEvent,
)

logger = get_logger(__name__)

# Channel names as registered in the router
CHANNEL_LIVE_TRAINS = "live-trains"
CHANNEL_ALERTS      = "alerts"
CHANNEL_DASHBOARD   = "dashboard"

_PUBLIC_CHANNELS = {CHANNEL_LIVE_TRAINS, CHANNEL_ALERTS}
_ADMIN_CHANNELS  = {CHANNEL_DASHBOARD}
_ALL_CHANNELS    = _PUBLIC_CHANNELS | _ADMIN_CHANNELS


class ConnectionManager:
    """
    Manages all active WebSocket connections grouped by channel.

    Architecture:
        - Each channel is a set of active WebSocket connections.
        - Broadcast sends to all connections in a channel concurrently.
        - Auth is validated on connect; role is checked for admin channels.
        - A single global instance is shared across the app (singleton via module).
    """

    def __init__(self) -> None:
        # channel_name → set of active WebSocket connections
        self._rooms: dict[str, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    # ── Connection lifecycle ──────────────────────────────────────────────────

    async def connect(
        self,
        websocket: WebSocket,
        channel: str,
        token: str | None,
    ) -> bool:
        """
        Accepts the WS upgrade, validates auth, registers the connection.
        Returns True on success, False if the connection was rejected.
        """
        if channel not in _ALL_CHANNELS:
            await websocket.accept()
            await self._send_error(websocket, WS_CLOSE_NOT_FOUND, "Channel not found")
            await websocket.close(code=WS_CLOSE_NOT_FOUND)
            return False

        # Admin channels require a valid admin JWT
        if channel in _ADMIN_CHANNELS:
            user_role = self._extract_role(token)
            if user_role is None:
                await websocket.accept()
                await self._send_error(websocket, WS_CLOSE_AUTH, "Authentication failed")
                await websocket.close(code=WS_CLOSE_AUTH)
                return False
            if user_role != "admin":
                await websocket.accept()
                await self._send_error(websocket, WS_CLOSE_FORBIDDEN, "Admin access required")
                await websocket.close(code=WS_CLOSE_FORBIDDEN)
                return False

        await websocket.accept()

        async with self._lock:
            self._rooms[channel].add(websocket)

        # Send connection confirmation frame
        await websocket.send_text(
            ConnectedEvent(channel=channel).model_dump_json()
        )
        logger.info("WS connected: channel=%s total=%d", channel, len(self._rooms[channel]))
        return True

    async def disconnect(self, websocket: WebSocket, channel: str) -> None:
        async with self._lock:
            self._rooms[channel].discard(websocket)
        logger.debug("WS disconnected: channel=%s remaining=%d", channel, len(self._rooms[channel]))

    # ── Broadcasting ──────────────────────────────────────────────────────────

    async def broadcast(self, channel: str, message: str) -> None:
        """Sends a JSON string to all connections in a channel concurrently."""
        async with self._lock:
            connections = set(self._rooms[channel])  # snapshot to avoid mutation during iteration

        if not connections:
            return

        dead: list[WebSocket] = []
        results = await asyncio.gather(
            *[ws.send_text(message) for ws in connections],
            return_exceptions=True,
        )
        for ws, result in zip(connections, results):
            if isinstance(result, Exception):
                dead.append(ws)

        # Clean up dead connections
        if dead:
            async with self._lock:
                for ws in dead:
                    self._rooms[channel].discard(ws)

    def connection_count(self, channel: str) -> int:
        return len(self._rooms[channel])

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _extract_role(token: str | None) -> str | None:
        """Returns the role claim from a JWT, or None if invalid/missing."""
        if not token:
            return None
        try:
            payload = decode_access_token(token)
            return payload.get("role")
        except JWTError:
            return None

    @staticmethod
    async def _send_error(websocket: WebSocket, code: int, message: str) -> None:
        try:
            await websocket.send_text(
                ErrorEvent(code=code, message=message).model_dump_json()
            )
        except Exception:
            pass


# Global singleton — imported by handlers and broadcaster
manager = ConnectionManager()
