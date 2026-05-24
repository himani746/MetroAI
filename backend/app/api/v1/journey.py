from fastapi import APIRouter, Depends, Query
import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, get_redis
from app.schemas.journey import ETAResponse, JourneyPlanRequest, JourneyPlanResponse
from app.services.journey_service import JourneyService

router = APIRouter(prefix="/journey", tags=["Journey Planner"])


@router.post("/plan", response_model=JourneyPlanResponse)
async def plan_journey(
    payload: JourneyPlanRequest,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
):
    return await JourneyService(db, redis).plan(payload)


@router.get("/eta", response_model=ETAResponse)
async def get_eta(
    station: str = Query(min_length=1),
    direction: str = Query(pattern="^(aluva|tripunithura)$"),
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
):
    return await JourneyService(db, redis).get_eta(station, direction)
