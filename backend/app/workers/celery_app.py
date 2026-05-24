from celery import Celery

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "kochi_metro",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.prediction_tasks",
        "app.workers.simulation_tasks",
        "app.workers.alert_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,   # Fair dispatch for long-running ML tasks
)
