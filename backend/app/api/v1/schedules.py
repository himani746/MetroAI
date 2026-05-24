from datetime import datetime

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_operator
from app.models.user import User
from app.schemas.schedule import ScheduleCreate, ScheduleResponse, ScheduleUpdate
from app.services.schedule_service import ScheduleService

router = APIRouter(prefix="/schedules", tags=["Schedules"])


@router.get("/train/{train_id}", response_model=list[ScheduleResponse])
async def list_by_train(
    train_id: int,
    from_time: datetime | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    return await ScheduleService(db).list_by_train(train_id, from_time)


@router.get("/station/{station_id}", response_model=list[ScheduleResponse])
async def list_by_station(
    station_id: int,
    from_time: datetime | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    return await ScheduleService(db).list_by_station(station_id, from_time)


@router.get("/{schedule_id}", response_model=ScheduleResponse)
async def get_schedule(schedule_id: int, db: AsyncSession = Depends(get_db)):
    return await ScheduleService(db).get_by_id(schedule_id)


@router.post("", response_model=ScheduleResponse, status_code=status.HTTP_201_CREATED)
async def create_schedule(
    payload: ScheduleCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_operator),
):
    return await ScheduleService(db).create(payload)


@router.patch("/{schedule_id}", response_model=ScheduleResponse)
async def update_schedule(
    schedule_id: int,
    payload: ScheduleUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_operator),
):
    return await ScheduleService(db).update(schedule_id, payload)


@router.delete("/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_schedule(
    schedule_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_operator),
):
    await ScheduleService(db).delete(schedule_id)
