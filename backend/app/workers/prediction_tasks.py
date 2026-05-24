import asyncio
from datetime import date

from app.core.logging import get_logger
from app.workers.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(name="prediction.run_daily_forecast", bind=True, max_retries=3)
def run_daily_forecast(self, target_date_str: str | None = None, event_impact: int = 0):
    """
    Celery task: runs the full 24-hour LSTM forecast for a target date.
    Scheduled hourly by Celery Beat. Also callable on-demand from admin endpoints.

    Uses asyncio.run() because Celery workers are synchronous.
    """
    target = date.fromisoformat(target_date_str) if target_date_str else date.today()
    logger.info("Running daily forecast for %s (event_impact=%d)", target, event_impact)

    try:
        asyncio.run(_async_forecast(target, event_impact))
        logger.info("Daily forecast completed for %s", target)
    except Exception as exc:
        logger.error("Forecast task failed for %s: %s", target, exc)
        raise self.retry(exc=exc, countdown=60)


async def _async_forecast(target_date: date, event_impact: int) -> None:
    """Async inner function — runs the full prediction pipeline."""
    import redis.asyncio as aioredis
    from sqlalchemy.ext.asyncio import AsyncSession

    from app.config import get_settings
    from app.db.session import AsyncSessionFactory
    from app.ml.model_loader import ModelLoader
    from app.ml.schemas import DayForecastRequest
    from app.services.prediction_service import PredictionService

    settings = get_settings()

    # Load model (cached singleton — fast after first call)
    loader = await ModelLoader.get_instance()
    if not loader.is_ready():
        await loader.load()

    redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)

    async with AsyncSessionFactory() as session:
        service = PredictionService(session, redis_client)
        await service.forecast_day(
            DayForecastRequest(
                target_date=target_date,
                event_impact_level=event_impact,
            )
        )
        await session.commit()

    await redis_client.aclose()


# ── Celery Beat schedule ──────────────────────────────────────────────────────

celery_app.conf.beat_schedule = {
    "hourly-forecast": {
        "task": "prediction.run_daily_forecast",
        "schedule": 3600.0,   # Every hour
        "args": [],
    },
}
