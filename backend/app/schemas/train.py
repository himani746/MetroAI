from datetime import datetime

from pydantic import Field

from app.models.train import TrainDirection, TrainStatus
from app.schemas.base import AppSchema


class TrainCreate(AppSchema):
    train_code: str = Field(min_length=2, max_length=20)
    current_station_id: int | None = None
    direction: TrainDirection
    occupancy_percent: int = Field(default=0, ge=0, le=100)
    status: TrainStatus = TrainStatus.at_station


class TrainUpdate(AppSchema):
    current_station_id: int | None = None
    direction: TrainDirection | None = None
    occupancy_percent: int | None = Field(default=None, ge=0, le=100)
    status: TrainStatus | None = None


class TrainResponse(AppSchema):
    id: int
    train_code: str
    current_station_id: int | None
    direction: TrainDirection
    occupancy_percent: int
    status: TrainStatus
    last_updated: datetime | None


class LiveTrainResponse(AppSchema):
    """Flattened response for the live map — includes station name to avoid extra lookups."""
    train_id: str
    station: str | None
    direction: TrainDirection
    occupancy: int
    status: TrainStatus
