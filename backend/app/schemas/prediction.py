from datetime import date, datetime

from app.schemas.base import AppSchema


class PredictionResponse(AppSchema):
    id: int
    prediction_date: date
    hour: int
    predicted_passengers: int
    predicted_headway_minutes: int
    event_impact_level: int
    model_version: str
    created_at: datetime
