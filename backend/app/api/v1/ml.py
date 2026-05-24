import redis.asyncio as aioredis
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, get_redis, require_operator
from app.ml.schemas import (
    DayForecastRequest,
    DayForecastResponse,
    OptimizeHeadwayRequest,
    OptimizeHeadwayResponse,
    PredictDemandRequest,
    PredictDemandResponse,
)
from app.models.user import User
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/ml", tags=["ML Inference"])


@router.post("/predict-demand", response_model=PredictDemandResponse)
async def predict_demand(
    payload: PredictDemandRequest,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    _: User = Depends(require_operator),
):
    """
    Single-step LSTM inference for a specific hour/day/month.
    Returns predicted passenger count and optimal headway.
    Not cached — suitable for real-time queries.
    """
    return await PredictionService(db, redis).predict_demand(payload)


@router.post("/forecast", response_model=DayForecastResponse)
async def forecast_day(
    payload: DayForecastRequest,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    _: User = Depends(require_operator),
):
    """
    Full 24-hour recursive LSTM forecast for a target date.
    Results are cached in Redis (55 min TTL) and persisted to the predictions table.
    Subsequent calls for the same date return the cached result instantly.
    """
    return await PredictionService(db, redis).forecast_day(payload)


@router.post("/optimize-headway", response_model=OptimizeHeadwayResponse)
async def optimize_headway(
    payload: OptimizeHeadwayRequest,
    _: User = Depends(require_operator),
):
    """
    Pure headway calculation — no ML inference, no DB.
    Accepts a passenger count and returns optimal headway using the
    capacity-based formula: headway = clamp(60 / ceil(demand / capacity), MIN, MAX).
    """
    from app.config import get_settings
    from app.ml.headway_optimizer import compute_headway

    settings = get_settings()
    capacity = payload.train_capacity or settings.ml_train_capacity
    trains_req, headway, status = compute_headway(
        payload.predicted_passengers, train_capacity=capacity
    )
    return OptimizeHeadwayResponse(
        predicted_passengers=payload.predicted_passengers,
        trains_required=trains_req,
        headway_minutes=headway,
        status=status,
        train_capacity_used=capacity,
    )
