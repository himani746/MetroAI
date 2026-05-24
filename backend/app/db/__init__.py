# Import Base and all models here so Alembic autogenerate picks them up
from app.db.base import Base
from app.models.user import User
from app.models.station import Station
from app.models.train import Train
from app.models.schedule import Schedule
from app.models.prediction import Prediction
from app.models.alert import Alert
from app.models.passenger_analytics import PassengerAnalytics

__all__ = [
    "Base",
    "User",
    "Station",
    "Train",
    "Schedule",
    "Prediction",
    "Alert",
    "PassengerAnalytics",
]
