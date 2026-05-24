from datetime import datetime

from pydantic import Field

from app.schemas.base import AppSchema


class StationCreate(AppSchema):
    name: str = Field(min_length=2, max_length=100)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    sequence_order: int = Field(ge=0)


class StationUpdate(AppSchema):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    latitude: float | None = Field(default=None, ge=-90.0, le=90.0)
    longitude: float | None = Field(default=None, ge=-180.0, le=180.0)
    is_active: bool | None = None


class StationResponse(AppSchema):
    id: int
    name: str
    latitude: float
    longitude: float
    sequence_order: int
    is_active: bool
    created_at: datetime
