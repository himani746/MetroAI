from fastapi import APIRouter

from app.api.v1.admin import router as admin_router
from app.api.v1.alerts import router as alerts_router
from app.api.v1.auth import router as auth_router
from app.api.v1.health import router as health_router
from app.api.v1.journey import router as journey_router
from app.api.v1.ml import router as ml_router
from app.api.v1.predictions import router as predictions_router
from app.api.v1.schedules import router as schedules_router
from app.api.v1.stations import router as stations_router
from app.api.v1.trains import router as trains_router

v1_router = APIRouter()

v1_router.include_router(health_router)
v1_router.include_router(auth_router)
v1_router.include_router(stations_router)
v1_router.include_router(trains_router)
v1_router.include_router(schedules_router)
v1_router.include_router(predictions_router)
v1_router.include_router(ml_router)
v1_router.include_router(alerts_router)
v1_router.include_router(journey_router)
v1_router.include_router(admin_router)
# WebSocket router is mounted at /ws in main.py — not here
