"""
Typed WebSocket event payloads.
Every message sent over any WS channel is one of these models.
Shapes match API_CONTRACTS.md exactly — do not modify field names.
"""
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import Field, field_serializer

from app.schemas.base import AppSchema

# ── Redis pub/sub channel names ───────────────────────────────────────────────
CHANNEL_LIVE_TRAINS = "ws:live_trains"
CHANNEL_ALERTS      = "ws:alerts"
CHANNEL_DASHBOARD   = "ws:dashboard"

# ── WS close codes (from contract) ───────────────────────────────────────────
WS_CLOSE_NORMAL    = 1000
WS_CLOSE_AUTH      = 4001
WS_CLOSE_FORBIDDEN = 4003
WS_CLOSE_NOT_FOUND = 4004

# ── Heartbeat interval ────────────────────────────────────────────────────────
HEARTBEAT_INTERVAL_SECONDS = 30


def _now() -> datetime:
    return datetime.now(timezone.utc)


# ── Base envelope ─────────────────────────────────────────────────────────────

class WSEvent(AppSchema):
    """Base for all outbound WS messages."""
    event: str
    timestamp: datetime = Field(default_factory=_now)

    @field_serializer("timestamp")
    def _ts(self, v: datetime) -> str:
        return v.isoformat()


# ── Connection lifecycle ──────────────────────────────────────────────────────

class ConnectedEvent(WSEvent):
    event: Literal["connected"] = "connected"
    channel: str


class HeartbeatEvent(WSEvent):
    event: Literal["heartbeat"] = "heartbeat"


class ErrorEvent(WSEvent):
    event: Literal["error"] = "error"
    code: int
    message: str


# ── /ws/live-trains ───────────────────────────────────────────────────────────

class TrainPositionData(AppSchema):
    train_id: str
    station: str | None
    direction: str          # "aluva" | "tripunithura"
    occupancy: int          # 0–100
    status: str             # "moving" | "at_station" | "out_of_service"
    progress: int           # 0–100, % progress to next station


class TrainPositionsEvent(WSEvent):
    event: Literal["train_positions"] = "train_positions"
    data: list[TrainPositionData]


# ── /ws/alerts ────────────────────────────────────────────────────────────────

class AlertCreatedData(AppSchema):
    id: int
    type: str
    severity: str
    message: str
    station_id: int | None
    station_name: str | None
    is_resolved: bool
    created_at: datetime

    @field_serializer("created_at")
    def _ts(self, v: datetime) -> str:
        return v.isoformat()


class AlertCreatedEvent(WSEvent):
    event: Literal["alert_created"] = "alert_created"
    data: AlertCreatedData


class AlertResolvedData(AppSchema):
    id: int
    is_resolved: bool
    resolved_at: datetime

    @field_serializer("resolved_at")
    def _ts(self, v: datetime) -> str:
        return v.isoformat()


class AlertResolvedEvent(WSEvent):
    event: Literal["alert_resolved"] = "alert_resolved"
    data: AlertResolvedData


# ── /ws/dashboard ─────────────────────────────────────────────────────────────

class ForecastCompletedData(AppSchema):
    target_date: str
    model_version: str
    peak_hours: list[int]
    total_predicted_passengers: int
    recommended_headway: int


class ForecastCompletedEvent(WSEvent):
    event: Literal["forecast_completed"] = "forecast_completed"
    data: ForecastCompletedData


class HeadwayApprovedData(AppSchema):
    headway_minutes: int
    applied_by: str
    applied_at: datetime

    @field_serializer("applied_at")
    def _ts(self, v: datetime) -> str:
        return v.isoformat()


class HeadwayApprovedEvent(WSEvent):
    event: Literal["headway_approved"] = "headway_approved"
    data: HeadwayApprovedData


class HeadwayRejectedData(AppSchema):
    rejected_by: str
    rejected_at: datetime

    @field_serializer("rejected_at")
    def _ts(self, v: datetime) -> str:
        return v.isoformat()


class HeadwayRejectedEvent(WSEvent):
    event: Literal["headway_rejected"] = "headway_rejected"
    data: HeadwayRejectedData


class SystemAlertData(AppSchema):
    message: str
    severity: str


class SystemAlertEvent(WSEvent):
    event: Literal["system_alert"] = "system_alert"
    data: SystemAlertData
