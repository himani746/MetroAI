from datetime import datetime

from pydantic import Field, model_validator

from app.schemas.base import AppSchema


class ScheduleCreate(AppSchema):
    train_id: int
    station_id: int
    scheduled_arrival: datetime
    scheduled_departure: datetime

    @model_validator(mode="after")
    def departure_after_arrival(self) -> "ScheduleCreate":
        if self.scheduled_departure <= self.scheduled_arrival:
            raise ValueError("scheduled_departure must be after scheduled_arrival")
        return self


class ScheduleUpdate(AppSchema):
    actual_arrival: datetime | None = None
    actual_departure: datetime | None = None
    delay_minutes: float | None = Field(default=None, ge=0)


class ScheduleResponse(AppSchema):
    id: int
    train_id: int
    station_id: int
    scheduled_arrival: datetime
    scheduled_departure: datetime
    actual_arrival: datetime | None
    actual_departure: datetime | None
    delay_minutes: float
    created_at: datetime
