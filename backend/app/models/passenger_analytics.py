import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class DataSource(str, enum.Enum):
    actual = "actual"
    predicted = "predicted"


class AnalyticsDirection(str, enum.Enum):
    aluva = "aluva"
    tripunithura = "tripunithura"


class PassengerAnalytics(Base):
    __tablename__ = "passenger_analytics"
    __table_args__ = (
        # Composite index for the most common query pattern: station + time range
        Index("ix_analytics_station_time", "station_id", "recorded_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    station_id: Mapped[int] = mapped_column(
        ForeignKey("stations.id", ondelete="CASCADE"), nullable=False
    )
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    passenger_count: Mapped[int] = mapped_column(Integer, nullable=False)
    direction: Mapped[AnalyticsDirection] = mapped_column(
        Enum(AnalyticsDirection, name="analytics_direction"), nullable=False
    )
    source: Mapped[DataSource] = mapped_column(
        Enum(DataSource, name="data_source"), nullable=False, default=DataSource.actual
    )

    station = relationship("Station", back_populates="analytics", lazy="noload")
