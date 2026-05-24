from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.station import Station
from app.repositories.base_repo import BaseRepository


class StationRepository(BaseRepository[Station]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Station, session)

    async def get_by_name(self, name: str) -> Station | None:
        result = await self.session.execute(
            select(Station).where(Station.name == name)
        )
        return result.scalar_one_or_none()

    async def list_ordered(self, active_only: bool = True):
        """Returns all stations ordered by sequence_order — used for map rendering."""
        stmt = select(Station).order_by(Station.sequence_order)
        if active_only:
            stmt = stmt.where(Station.is_active.is_(True))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def name_exists(self, name: str) -> bool:
        return await self.get_by_name(name) is not None
