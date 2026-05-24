from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_admin
from app.models.user import User
from app.schemas.station import StationCreate, StationResponse, StationUpdate
from app.services.station_service import StationService

router = APIRouter(prefix="/stations", tags=["Stations"])


@router.get("", response_model=list[StationResponse])
async def list_stations(
    active_only: bool = Query(default=True),
    db: AsyncSession = Depends(get_db),
):
    return await StationService(db).list_all(active_only=active_only)


@router.get("/{station_id}", response_model=StationResponse)
async def get_station(station_id: int, db: AsyncSession = Depends(get_db)):
    return await StationService(db).get_by_id(station_id)


@router.post("", response_model=StationResponse, status_code=status.HTTP_201_CREATED)
async def create_station(
    payload: StationCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await StationService(db).create(payload)


@router.patch("/{station_id}", response_model=StationResponse)
async def update_station(
    station_id: int,
    payload: StationUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await StationService(db).update(station_id, payload)


@router.delete("/{station_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_station(
    station_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    await StationService(db).delete(station_id)


@router.post("/seed", status_code=status.HTTP_200_OK)
async def seed_stations(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Idempotent seed — inserts all 25 Blue Line stations. Safe to call multiple times."""
    return await StationService(db).seed()
