from sqlalchemy import Boolean, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Station(Base, TimestampMixin):
    __tablename__ = "stations"
    __table_args__ = (UniqueConstraint("sequence_order", name="uq_station_sequence"),)

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    # Position on the single Blue Line (0 = Aluva, 24 = Tripunithura Terminal)
    sequence_order: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships populated in later phases
    trains = relationship("Train", back_populates="current_station", lazy="noload")
    schedules = relationship("Schedule", back_populates="station", lazy="noload")
    alerts = relationship("Alert", back_populates="station", lazy="noload")
    analytics = relationship("PassengerAnalytics", back_populates="station", lazy="noload")
