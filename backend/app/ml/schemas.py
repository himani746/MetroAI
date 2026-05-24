from datetime import date

from pydantic import Field, field_validator

from app.schemas.base import AppSchema


class HourlyPrediction(AppSchema):
    """Single-hour prediction output — mirrors the run_date_prediction.py output row."""
    hour: int = Field(ge=6, le=23)
    predicted_passengers: int
    predicted_headway_minutes: int
    trains_required: int
    status: str                  # PEAK | NORMAL | LOW
    event_impact_level: int


class DayForecastRequest(AppSchema):
    target_date: date
    event_impact_level: int = Field(default=0, ge=0, le=5)


class DayForecastResponse(AppSchema):
    target_date: date
    day_of_week: str
    model_version: str
    hourly: list[HourlyPrediction]
    peak_hours: list[int]
    total_predicted_passengers: int


class PredictDemandRequest(AppSchema):
    hour: int = Field(ge=0, le=23)
    day_of_week: int = Field(ge=0, le=6)
    month: int = Field(ge=1, le=12)
    event_impact_level: int = Field(default=0, ge=0, le=5)


class PredictDemandResponse(AppSchema):
    hour: int
    predicted_passengers: int
    predicted_headway_minutes: int
    trains_required: int
    status: str


class OptimizeHeadwayRequest(AppSchema):
    predicted_passengers: int = Field(ge=0)
    train_capacity: int | None = None    # Overrides config default if provided


class OptimizeHeadwayResponse(AppSchema):
    predicted_passengers: int
    trains_required: int
    headway_minutes: int
    status: str
    train_capacity_used: int
