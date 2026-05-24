from datetime import date

from sqlalchemy import Date, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class Prediction(Base, TimestampMixin):
    __tablename__ = "predictions"
    __table_args__ = (
        UniqueConstraint("prediction_date", "hour", name="uq_prediction_date_hour"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    prediction_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    # Operational hours: 6–23
    hour: Mapped[int] = mapped_column(Integer, nullable=False)
    predicted_passengers: Mapped[int] = mapped_column(Integer, nullable=False)
    predicted_headway_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    # 0 = no event, higher = stronger event impact (from dataset)
    event_impact_level: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # Tracks which model artifact produced this prediction
    model_version: Mapped[str] = mapped_column(String(50), nullable=False, default="v3")
