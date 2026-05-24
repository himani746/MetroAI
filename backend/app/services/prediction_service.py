import json
from datetime import date, datetime, timezone

import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.core.logging import get_logger
from app.ml.headway_optimizer import compute_headway
from app.ml.model_loader import ModelLoader
from app.ml.predictor import Predictor
from app.ml.schemas import (
    DayForecastRequest,
    DayForecastResponse,
    OptimizeHeadwayRequest,
    OptimizeHeadwayResponse,
    PredictDemandRequest,
    PredictDemandResponse,
)
from app.repositories.prediction_repo import PredictionRepository
from app.schemas.prediction import PredictionResponse

logger = get_logger(__name__)

# Redis key patterns
_FORECAST_KEY = "forecast:{date}"
_HOURLY_KEY = "predictions:hourly:{date}"
_CACHE_TTL_SECONDS = 55 * 60   # 55 minutes — expires before next hourly Celery job


class PredictionService:

    def __init__(self, session: AsyncSession, redis: aioredis.Redis) -> None:
        self._repo = PredictionRepository(session)
        self._redis = redis

    async def _get_predictor(self) -> Predictor:
        loader = await ModelLoader.get_instance()
        return Predictor(loader)

    # ── Forecast (full day) ───────────────────────────────────────────────────

    async def forecast_day(self, request: DayForecastRequest) -> DayForecastResponse:
        """
        Returns a full 24-hour forecast for the target date.
        Cache hit: returns Redis-cached result instantly.
        Cache miss: runs ML inference, persists to DB, caches result.
        """
        cache_key = _FORECAST_KEY.format(date=request.target_date.isoformat())

        # 1. Cache check
        cached = await self._redis.get(cache_key)
        if cached:
            logger.debug("Forecast cache hit for %s", request.target_date)
            return DayForecastResponse.model_validate_json(cached)

        # 2. ML inference
        predictor = await self._get_predictor()
        result = await predictor.forecast_day(
            target_date=request.target_date,
            event_impact_level=request.event_impact_level,
        )

        # 3. Persist each hour to DB
        for hourly in result.hourly:
            await self._repo.upsert_hourly(
                prediction_date=request.target_date,
                hour=hourly.hour,
                predicted_passengers=hourly.predicted_passengers,
                predicted_headway_minutes=hourly.predicted_headway_minutes,
                event_impact_level=hourly.event_impact_level,
                model_version=result.model_version,
            )

        # 4. Cache the full response
        await self._redis.setex(
            cache_key,
            _CACHE_TTL_SECONDS,
            result.model_dump_json(),
        )

        return result

    # ── Single-step demand prediction ─────────────────────────────────────────

    async def predict_demand(self, request: PredictDemandRequest) -> PredictDemandResponse:
        """
        Single-step inference for a specific hour/day/month combination.
        Not cached — used for real-time ETA and journey planner queries.
        """
        predictor = await self._get_predictor()
        return await predictor.predict_single(
            hour=request.hour,
            day_of_week=request.day_of_week,
            month=request.month,
            event_impact=request.event_impact_level,
        )

    # ── Headway optimization ──────────────────────────────────────────────────

    async def optimize_headway(self, request: OptimizeHeadwayRequest) -> OptimizeHeadwayResponse:
        """
        Pure headway calculation — no ML inference, no DB.
        Accepts a passenger count and returns the optimal headway.
        """
        from app.config import get_settings
        settings = get_settings()
        capacity = request.train_capacity or settings.ml_train_capacity

        trains_req, headway, status = compute_headway(
            request.predicted_passengers,
            train_capacity=capacity,
        )
        return OptimizeHeadwayResponse(
            predicted_passengers=request.predicted_passengers,
            trains_required=trains_req,
            headway_minutes=headway,
            status=status,
            train_capacity_used=capacity,
        )

    # ── DB-backed hourly predictions ──────────────────────────────────────────

    async def get_hourly_predictions(self, prediction_date: date) -> list[PredictionResponse]:
        """
        Returns persisted hourly predictions for a date from the DB.
        Used by GET /predictions/hourly — reads from DB, not ML inference.
        """
        cache_key = _HOURLY_KEY.format(date=prediction_date.isoformat())

        cached = await self._redis.get(cache_key)
        if cached:
            data = json.loads(cached)
            return [PredictionResponse.model_validate(row) for row in data]

        rows = await self._repo.get_by_date(prediction_date)
        if not rows:
            raise NotFoundException(
                f"No predictions found for {prediction_date}. "
                "Run POST /ml/forecast first to generate predictions."
            )

        responses = [PredictionResponse.model_validate(r) for r in rows]

        await self._redis.setex(
            cache_key,
            _CACHE_TTL_SECONDS,
            json.dumps([r.model_dump(mode="json") for r in responses]),
        )
        return responses
