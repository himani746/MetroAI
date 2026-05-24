from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.schedule_repo import ScheduleRepository
from app.repositories.station_repo import StationRepository
from app.repositories.train_repo import TrainRepository
from app.schemas.schedule import ScheduleCreate, ScheduleResponse, ScheduleUpdate


class ScheduleService:

    def __init__(self, session: AsyncSession) -> None:
        self._repo = ScheduleRepository(session)
        self._train_repo = TrainRepository(session)
        self._station_repo = StationRepository(session)

    async def create(self, payload: ScheduleCreate) -> ScheduleResponse:
        # Validate FK existence before insert
        await self._train_repo.get_or_raise(payload.train_id)
        await self._station_repo.get_or_raise(payload.station_id)

        schedule = await self._repo.create(**payload.model_dump())
        return ScheduleResponse.model_validate(schedule)

    async def update(self, schedule_id: int, payload: ScheduleUpdate) -> ScheduleResponse:
        schedule = await self._repo.get_or_raise(schedule_id)
        data = payload.model_dump(exclude_none=True)

        # Auto-calculate delay if actual_arrival is provided
        if "actual_arrival" in data and data["actual_arrival"]:
            delay = (data["actual_arrival"] - schedule.scheduled_arrival).total_seconds() / 60
            data.setdefault("delay_minutes", max(0.0, delay))

        updated = await self._repo.update(schedule, **data)
        return ScheduleResponse.model_validate(updated)

    async def list_by_train(
        self, train_id: int, from_time: datetime | None = None
    ) -> Sequence[ScheduleResponse]:
        await self._train_repo.get_or_raise(train_id)
        schedules = await self._repo.list_by_train(train_id, from_time)
        return [ScheduleResponse.model_validate(s) for s in schedules]

    async def list_by_station(
        self, station_id: int, from_time: datetime | None = None
    ) -> Sequence[ScheduleResponse]:
        await self._station_repo.get_or_raise(station_id)
        schedules = await self._repo.list_by_station(station_id, from_time)
        return [ScheduleResponse.model_validate(s) for s in schedules]

    async def get_by_id(self, schedule_id: int) -> ScheduleResponse:
        schedule = await self._repo.get_or_raise(schedule_id)
        return ScheduleResponse.model_validate(schedule)

    async def delete(self, schedule_id: int) -> None:
        schedule = await self._repo.get_or_raise(schedule_id)
        await self._repo.delete(schedule)
