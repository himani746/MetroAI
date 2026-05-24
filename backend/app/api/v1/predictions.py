from datetime import date

import redis.asyncio as aioredis
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, get_redis, require_operator
from app.models.user import User
from app.schemas.prediction import PredictionResponse
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/predictions", tags=["Predictions"])


@router.get("/hourly", response_model=list[PredictionResponse])
async def get_hourly_predictions(
    prediction_date: date = Query(default=None),
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    _: User = Depends(require_operator),
):
    """
    Returns persisted hourly predictions for a date.
    Defaults to today if no date is provided.
    Run POST /ml/forecast first to generate predictions for a date.
    """
    target = prediction_date or date.today()
    return await PredictionService(db, redis).get_hourly_predictions(target)
