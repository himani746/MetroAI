from datetime import datetime

from pydantic import Field

from app.schemas.base import AppSchema


class ApproveHeadwayRequest(AppSchema):
    headway_minutes: int = Field(ge=3, le=15)
    trains_required: int = Field(default=6, ge=1, le=50)
    reason: str | None = None


class ApproveHeadwayResponse(AppSchema):
    success: bool
    headway_minutes: int
    trains_required: int
    applied_at: datetime
    applied_by: str


class TriggerForecastRequest(AppSchema):
    target_date: str                          # ISO date string
    event_impact_level: int = Field(default=0, ge=0, le=5)


class TriggerForecastResponse(AppSchema):
    success: bool
    task_id: str
    target_date: str
    message: str


class SystemStatusResponse(AppSchema):
    api: str
    database: str
    redis: str
    ml_model: str
    ml_model_version: str
    active_trains: int
    active_alerts: int
    last_forecast_at: datetime | None
    timestamp: datetime
