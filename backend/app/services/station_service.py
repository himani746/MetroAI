from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException
from app.repositories.station_repo import StationRepository
from app.schemas.station import StationCreate, StationResponse, StationUpdate

# All 25 stations from script.js with real approximate coordinates
_SEED_STATIONS: list[dict] = [
    {"name": "Aluva",               "latitude": 10.1004, "longitude": 76.3519, "sequence_order": 0},
    {"name": "Pulinchodu",          "latitude": 10.0889, "longitude": 76.3499, "sequence_order": 1},
    {"name": "Companypady",         "latitude": 10.0776, "longitude": 76.3480, "sequence_order": 2},
    {"name": "Ambattukavu",         "latitude": 10.0663, "longitude": 76.3461, "sequence_order": 3},
    {"name": "Muttom",              "latitude": 10.0550, "longitude": 76.3442, "sequence_order": 4},
    {"name": "Kalamassery",         "latitude": 10.0550, "longitude": 76.3300, "sequence_order": 5},
    {"name": "Cochin University",   "latitude": 10.0450, "longitude": 76.3250, "sequence_order": 6},
    {"name": "Pathadipalam",        "latitude": 10.0350, "longitude": 76.3200, "sequence_order": 7},
    {"name": "Edapally",            "latitude": 10.0250, "longitude": 76.3080, "sequence_order": 8},
    {"name": "Changampuzha Park",   "latitude": 10.0150, "longitude": 76.3020, "sequence_order": 9},
    {"name": "Palarivattom",        "latitude": 10.0050, "longitude": 76.2980, "sequence_order": 10},
    {"name": "JLN Stadium",         "latitude": 9.9950,  "longitude": 76.2940, "sequence_order": 11},
    {"name": "Kaloor",              "latitude": 9.9880,  "longitude": 76.2900, "sequence_order": 12},
    {"name": "Town Hall",           "latitude": 9.9810,  "longitude": 76.2860, "sequence_order": 13},
    {"name": "M.G Road",            "latitude": 9.9740,  "longitude": 76.2820, "sequence_order": 14},
    {"name": "Maharaja's College",  "latitude": 9.9680,  "longitude": 76.2800, "sequence_order": 15},
    {"name": "Ernakulam South",     "latitude": 9.9620,  "longitude": 76.2780, "sequence_order": 16},
    {"name": "Kadavanthra",         "latitude": 9.9560,  "longitude": 76.2760, "sequence_order": 17},
    {"name": "Elamkulam",           "latitude": 9.9500,  "longitude": 76.2740, "sequence_order": 18},
    {"name": "Vyttila",             "latitude": 9.9440,  "longitude": 76.2900, "sequence_order": 19},
    {"name": "Thaikoodam",          "latitude": 9.9380,  "longitude": 76.3000, "sequence_order": 20},
    {"name": "Petta",               "latitude": 9.9320,  "longitude": 76.3100, "sequence_order": 21},
    {"name": "Vadakkekotta",        "latitude": 9.9260,  "longitude": 76.3200, "sequence_order": 22},
    {"name": "SN Junction",         "latitude": 9.9200,  "longitude": 76.3300, "sequence_order": 23},
    {"name": "Tripunithura Terminal","latitude": 9.9450, "longitude": 76.3510, "sequence_order": 24},
]


class StationService:

    def __init__(self, session: AsyncSession) -> None:
        self._repo = StationRepository(session)

    async def list_all(self, active_only: bool = True) -> Sequence[StationResponse]:
        stations = await self._repo.list_ordered(active_only=active_only)
        return [StationResponse.model_validate(s) for s in stations]

    async def get_by_id(self, station_id: int) -> StationResponse:
        station = await self._repo.get_or_raise(station_id)
        return StationResponse.model_validate(station)

    async def create(self, payload: StationCreate) -> StationResponse:
        if await self._repo.name_exists(payload.name):
            raise ConflictException(f"Station '{payload.name}' already exists")
        station = await self._repo.create(**payload.model_dump())
        return StationResponse.model_validate(station)

    async def update(self, station_id: int, payload: StationUpdate) -> StationResponse:
        station = await self._repo.get_or_raise(station_id)
        updated = await self._repo.update(
            station, **payload.model_dump(exclude_none=True)
        )
        return StationResponse.model_validate(updated)

    async def delete(self, station_id: int) -> None:
        station = await self._repo.get_or_raise(station_id)
        await self._repo.delete(station)

    async def seed(self) -> dict:
        """
        Idempotent seed — inserts all 25 Blue Line stations if they don't exist.
        Safe to call multiple times.
        """
        created, skipped = 0, 0
        for data in _SEED_STATIONS:
            if not await self._repo.name_exists(data["name"]):
                await self._repo.create(**data)
                created += 1
            else:
                skipped += 1
        return {"created": created, "skipped": skipped, "total": len(_SEED_STATIONS)}
