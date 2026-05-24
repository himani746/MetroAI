from fastapi import APIRouter, Depends
import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, get_redis, require_admin
from app.models.user import User
from app.schemas.admin import (
    ApproveHeadwayRequest,
    ApproveHeadwayResponse,
    SystemStatusResponse,
    TriggerForecastRequest,
    TriggerForecastResponse,
)
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/approve-headway", response_model=ApproveHeadwayResponse)
async def approve_headway(
    payload: ApproveHeadwayRequest,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    current_user: User = Depends(require_admin),
):
    return await AdminService(db, redis).approve_headway(payload, current_user)


@router.post("/reject-headway")
async def reject_headway(
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    current_user: User = Depends(require_admin),
):
    return await AdminService(db, redis).reject_headway(current_user)


@router.post("/trigger-forecast", response_model=TriggerForecastResponse)
async def trigger_forecast(
    payload: TriggerForecastRequest,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    current_user: User = Depends(require_admin),
):
    return await AdminService(db, redis).trigger_forecast(payload, current_user)


@router.get("/system-status", response_model=SystemStatusResponse)
async def system_status(
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    _: User = Depends(require_admin),
):
    return await AdminService(db, redis).get_system_status()
