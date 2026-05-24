from datetime import datetime
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schedule import Schedule
from app.repositories.base_repo import BaseRepository


class ScheduleRepository(BaseRepository[Schedule]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Schedule, session)

    async def list_by_train(
        self, train_id: int, from_time: datetime | None = None
    ) -> Sequence[Schedule]:
        stmt = (
            select(Schedule)
            .where(Schedule.train_id == train_id)
            .order_by(Schedule.scheduled_arrival)
        )
        if from_time:
            stmt = stmt.where(Schedule.scheduled_arrival >= from_time)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def list_by_station(
        self, station_id: int, from_time: datetime | None = None
    ) -> Sequence[Schedule]:
        stmt = (
            select(Schedule)
            .where(Schedule.station_id == station_id)
            .order_by(Schedule.scheduled_arrival)
        )
        if from_time:
            stmt = stmt.where(Schedule.scheduled_arrival >= from_time)
        result = await self.session.execute(stmt)
        return result.scalars().all()
