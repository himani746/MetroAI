from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, require_admin
from app.models.user import User
from app.schemas.train import LiveTrainResponse, TrainCreate, TrainResponse, TrainUpdate
from app.services.train_service import TrainService

router = APIRouter(prefix="/trains", tags=["Trains"])


@router.get("/live", response_model=list[LiveTrainResponse])
async def list_live_trains(db: AsyncSession = Depends(get_db)):
    """Returns all in-service trains with current station and occupancy."""
    return await TrainService(db).list_live()


@router.get("/{train_id}", response_model=TrainResponse)
async def get_train(train_id: int, db: AsyncSession = Depends(get_db)):
    return await TrainService(db).get_by_id(train_id)


@router.post("", response_model=TrainResponse, status_code=status.HTTP_201_CREATED)
async def create_train(
    payload: TrainCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await TrainService(db).create(payload)


@router.patch("/{train_id}", response_model=TrainResponse)
async def update_train(
    train_id: int,
    payload: TrainUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await TrainService(db).update(train_id, payload)


@router.post("/seed", status_code=status.HTTP_200_OK)
async def seed_trains(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Idempotent seed — inserts the 6 initial Blue Line trains."""
    return await TrainService(db).seed()
