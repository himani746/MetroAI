from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException
from app.repositories.train_repo import TrainRepository
from app.schemas.train import LiveTrainResponse, TrainCreate, TrainResponse, TrainUpdate

# Seed data matching the 6 trains from script.js
_SEED_TRAINS: list[dict] = [
    {"train_code": "KM-101", "current_station_id": 1,  "direction": "tripunithura", "occupancy_percent": 45, "status": "at_station"},
    {"train_code": "KM-103", "current_station_id": 9,  "direction": "tripunithura", "occupancy_percent": 62, "status": "moving"},
    {"train_code": "KM-105", "current_station_id": 17, "direction": "tripunithura", "occupancy_percent": 38, "status": "at_station"},
    {"train_code": "KM-202", "current_station_id": 25, "direction": "aluva",        "occupancy_percent": 55, "status": "at_station"},
    {"train_code": "KM-204", "current_station_id": 17, "direction": "aluva",        "occupancy_percent": 70, "status": "moving"},
    {"train_code": "KM-206", "current_station_id": 8,  "direction": "aluva",        "occupancy_percent": 30, "status": "moving"},
]


class TrainService:

    def __init__(self, session: AsyncSession) -> None:
        self._repo = TrainRepository(session)

    async def list_live(self) -> list[LiveTrainResponse]:
        trains = await self._repo.list_live()
        return [
            LiveTrainResponse(
                train_id=t.train_code,
                station=t.current_station.name if t.current_station else None,
                direction=t.direction,
                occupancy=t.occupancy_percent,
                status=t.status,
            )
            for t in trains
        ]

    async def get_by_id(self, train_id: int) -> TrainResponse:
        train = await self._repo.get_or_raise(train_id)
        return TrainResponse.model_validate(train)

    async def create(self, payload: TrainCreate) -> TrainResponse:
        if await self._repo.get_by_code(payload.train_code):
            raise ConflictException(f"Train '{payload.train_code}' already exists")
        train = await self._repo.create(
            **payload.model_dump(),
            last_updated=datetime.now(timezone.utc),
        )
        return TrainResponse.model_validate(train)

    async def update(self, train_id: int, payload: TrainUpdate) -> TrainResponse:
        train = await self._repo.get_or_raise(train_id)
        updated = await self._repo.update(
            train,
            **payload.model_dump(exclude_none=True),
            last_updated=datetime.now(timezone.utc),
        )
        return TrainResponse.model_validate(updated)

    async def seed(self) -> dict:
        """Idempotent seed — inserts the 6 initial trains if they don't exist."""
        created, skipped = 0, 0
        for data in _SEED_TRAINS:
            if not await self._repo.get_by_code(data["train_code"]):
                await self._repo.create(**data, last_updated=datetime.now(timezone.utc))
                created += 1
            else:
                skipped += 1
        return {"created": created, "skipped": skipped, "total": len(_SEED_TRAINS)}
