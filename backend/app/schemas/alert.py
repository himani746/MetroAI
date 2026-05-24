from datetime import datetime

from pydantic import Field

from app.models.alert import AlertSeverity, AlertType
from app.schemas.base import AppSchema


class AlertCreate(AppSchema):
    type: AlertType
    severity: AlertSeverity
    message: str = Field(min_length=1)
    station_id: int | None = None


class AlertResponse(AppSchema):
    id: int
    type: AlertType
    severity: AlertSeverity
    message: str
    station_id: int | None
    station_name: str | None       # Denormalized for frontend display
    is_resolved: bool
    resolved_at: datetime | None
    created_at: datetime
