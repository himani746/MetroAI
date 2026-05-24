from pydantic import Field, model_validator

from app.schemas.base import AppSchema


class JourneyPlanRequest(AppSchema):
    from_station: str = Field(min_length=1)
    to_station: str = Field(min_length=1)

    @model_validator(mode="after")
    def stations_must_differ(self) -> "JourneyPlanRequest":
        if self.from_station.strip().lower() == self.to_station.strip().lower():
            raise ValueError("from_station and to_station must be different")
        return self


class JourneyPlanResponse(AppSchema):
    from_station: str
    to_station: str
    stops: int
    duration_minutes: int
    fare_inr: int
    intermediate_stations: list[str]
    direction: str                  # "aluva" | "tripunithura"


class ETAResponse(AppSchema):
    station: str
    direction: str
    next_train_id: str
    eta_minutes: int
    current_train_station: str
