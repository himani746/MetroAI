from datetime import datetime, timezone

import redis.asyncio as aioredis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.user import User
from app.repositories.alert_repo import AlertRepository
from app.schemas.admin import (
    ApproveHeadwayRequest,
    ApproveHeadwayResponse,
    SystemStatusResponse,
    TriggerForecastRequest,
    TriggerForecastResponse,
)
from app.websocket import broadcaster

logger = get_logger(__name__)

_ACTIVE_HEADWAY_KEY      = "system:active_headway"
_ACTIVE_TRAIN_COUNT_KEY  = "system:active_train_count"
_LAST_FORECAST_KEY       = "system:last_forecast_at"


class AdminService:

    def __init__(self, session: AsyncSession, redis: aioredis.Redis) -> None:
        self._session = session
        self._redis = redis
        self._alert_repo = AlertRepository(session)

    async def approve_headway(
        self,
        payload: ApproveHeadwayRequest,
        current_user: User,
    ) -> ApproveHeadwayResponse:
        now = datetime.now(timezone.utc)

        # Persist active headway and train count in Redis for simulation/display
        await self._redis.set(
            _ACTIVE_HEADWAY_KEY,
            str(payload.headway_minutes),
            ex=3600,
        )
        await self._redis.set(
            _ACTIVE_TRAIN_COUNT_KEY,
            str(payload.trains_required),
            ex=3600,
        )

        # Broadcast to admin dashboard channel
        await broadcaster.publish_headway_approved(
            redis=self._redis,
            headway_minutes=payload.headway_minutes,
            applied_by=current_user.name,
        )

        return ApproveHeadwayResponse(
            success=True,
            headway_minutes=payload.headway_minutes,
            trains_required=payload.trains_required,
            applied_at=now,
            applied_by=current_user.name,
        )

    async def reject_headway(self, current_user: User) -> dict:
        await broadcaster.publish_headway_rejected(
            redis=self._redis,
            rejected_by=current_user.name,
        )
        return {"success": True, "rejected_by": current_user.name}

    async def trigger_forecast(
        self,
        payload: TriggerForecastRequest,
        current_user: User,
    ) -> TriggerForecastResponse:
        from app.workers.prediction_tasks import run_daily_forecast

        task = run_daily_forecast.delay(
            target_date_str=payload.target_date,
            event_impact=payload.event_impact_level,
        )
        logger.info(
            "Forecast triggered by %s for %s (task=%s)",
            current_user.name, payload.target_date, task.id,
        )
        return TriggerForecastResponse(
            success=True,
            task_id=task.id,
            target_date=payload.target_date,
            message="Forecast job queued successfully",
        )

    async def get_system_status(self) -> SystemStatusResponse:
        now = datetime.now(timezone.utc)

        # DB check
        db_status = "ok"
        try:
            await self._session.execute(text("SELECT 1"))
        except Exception:
            db_status = "error"

        # Redis check
        redis_status = "ok"
        try:
            await self._redis.ping()
        except Exception:
            redis_status = "error"

        # ML model status
        ml_status = "not_loaded"
        ml_version = "unknown"
        try:
            from app.ml.model_loader import ModelLoader
            loader = await ModelLoader.get_instance()
            if loader.is_ready():
                ml_status = "loaded"
                ml_version = loader.model_version
        except Exception:
            pass

        # Active train count from simulation state
        active_trains = 0
        try:
            import json
            raw = await self._redis.get("sim:trains")
            if raw:
                trains = json.loads(raw)
                active_trains = sum(1 for t in trains if t["status"] != "out_of_service")
        except Exception:
            pass

        # Active alert count
        active_alerts = await self._alert_repo.count_active()

        # Last forecast timestamp
        last_forecast_at: datetime | None = None
        try:
            raw_ts = await self._redis.get(_LAST_FORECAST_KEY)
            if raw_ts:
                last_forecast_at = datetime.fromisoformat(raw_ts)
        except Exception:
            pass

        return SystemStatusResponse(
            api="ok",
            database=db_status,
            redis=redis_status,
            ml_model=ml_status,
            ml_model_version=ml_version,
            active_trains=active_trains,
            active_alerts=active_alerts,
            last_forecast_at=last_forecast_at,
            timestamp=now,
        )
