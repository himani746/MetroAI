"""
Alert Celery tasks.

Runs hourly to check current LSTM predictions and auto-generate
peak-load alerts when predicted demand exceeds thresholds.
"""
import asyncio
from datetime import date

from app.core.logging import get_logger
from app.workers.celery_app import celery_app

logger = get_logger(__name__)

# Passenger threshold above which a peak_load alert is generated
_PEAK_THRESHOLD = 8000


@celery_app.task(name="alerts.check_peak_load", ignore_result=True)
def check_peak_load():
    """
    Checks today's hourly predictions and creates peak_load alerts
    for hours where predicted passengers exceed the threshold.
    """
    asyncio.run(_async_check_peak_load())


async def _async_check_peak_load():
    import redis.asyncio as aioredis
    from sqlalchemy.ext.asyncio import AsyncSession

    from app.config import get_settings
    from app.db.session import AsyncSessionFactory
    from app.models.alert import AlertSeverity, AlertType
    from app.repositories.prediction_repo import PredictionRepository
    from app.schemas.alert import AlertCreate
    from app.services.alert_service import AlertService

    settings = get_settings()
    redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)

    try:
        async with AsyncSessionFactory() as session:
            pred_repo = PredictionRepository(session)
            predictions = await pred_repo.get_by_date(date.today())

            alert_service = AlertService(session, redis_client)

            for pred in predictions:
                if pred.predicted_passengers >= _PEAK_THRESHOLD:
                    severity = (
                        AlertSeverity.critical
                        if pred.predicted_passengers >= 12000
                        else AlertSeverity.warning
                    )
                    await alert_service.create(AlertCreate(
                        type=AlertType.peak_load,
                        severity=severity,
                        message=(
                            f"High demand predicted at {pred.hour:02d}:00 — "
                            f"{pred.predicted_passengers:,} passengers. "
                            f"Recommended headway: {pred.predicted_headway_minutes} min."
                        ),
                        station_id=None,
                    ))
            await session.commit()
            logger.info("Peak load check completed for %s", date.today())
    finally:
        await redis_client.aclose()


# Add to beat schedule
celery_app.conf.beat_schedule.update({
    "peak-load-check": {
        "task": "alerts.check_peak_load",
        "schedule": 3600.0,   # Every hour
    },
})
