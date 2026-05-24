from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.train import Train, TrainStatus
from app.repositories.base_repo import BaseRepository


class TrainRepository(BaseRepository[Train]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Train, session)

    async def get_with_station(self, train_id: int) -> Train | None:
        """Fetches a single train with its current_station eagerly loaded."""
        result = await self.session.execute(
            select(Train)
            .options(selectinload(Train.current_station))
            .where(Train.id == train_id)
        )
        return result.scalar_one_or_none()

    async def list_live(self) -> list[Train]:
        """
        Returns all in-service trains with station eagerly loaded.
        Used by GET /trains/live — avoids N+1 on station name lookup.
        """
        result = await self.session.execute(
            select(Train)
            .options(selectinload(Train.current_station))
            .where(Train.status != TrainStatus.out_of_service)
            .order_by(Train.train_code)
        )
        return list(result.scalars().all())

    async def get_by_code(self, train_code: str) -> Train | None:
        result = await self.session.execute(
            select(Train).where(Train.train_code == train_code)
        )
        return result.scalar_one_or_none()
