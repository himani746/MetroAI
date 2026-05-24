from datetime import date
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.prediction import Prediction
from app.repositories.base_repo import BaseRepository


class PredictionRepository(BaseRepository[Prediction]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Prediction, session)

    async def get_by_date(self, prediction_date: date) -> Sequence[Prediction]:
        """Returns all hourly predictions for a given date, ordered by hour."""
        result = await self.session.execute(
            select(Prediction)
            .where(Prediction.prediction_date == prediction_date)
            .order_by(Prediction.hour)
        )
        return result.scalars().all()

    async def get_by_date_hour(self, prediction_date: date, hour: int) -> Prediction | None:
        result = await self.session.execute(
            select(Prediction).where(
                Prediction.prediction_date == prediction_date,
                Prediction.hour == hour,
            )
        )
        return result.scalar_one_or_none()

    async def upsert_hourly(
        self,
        prediction_date: date,
        hour: int,
        predicted_passengers: int,
        predicted_headway_minutes: int,
        event_impact_level: int,
        model_version: str,
    ) -> Prediction:
        """
        Insert or update a prediction row for (date, hour).
        Uses PostgreSQL ON CONFLICT DO UPDATE for idempotent writes.
        """
        stmt = (
            insert(Prediction)
            .values(
                prediction_date=prediction_date,
                hour=hour,
                predicted_passengers=predicted_passengers,
                predicted_headway_minutes=predicted_headway_minutes,
                event_impact_level=event_impact_level,
                model_version=model_version,
            )
            .on_conflict_do_update(
                constraint="uq_prediction_date_hour",
                set_={
                    "predicted_passengers": predicted_passengers,
                    "predicted_headway_minutes": predicted_headway_minutes,
                    "event_impact_level": event_impact_level,
                    "model_version": model_version,
                },
            )
            .returning(Prediction)
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.scalar_one()
