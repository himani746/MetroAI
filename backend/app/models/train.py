import enum

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class TrainDirection(str, enum.Enum):
    aluva = "aluva"           # Northbound (index decreasing)
    tripunithura = "tripunithura"  # Southbound (index increasing)


class TrainStatus(str, enum.Enum):
    moving = "moving"
    at_station = "at_station"
    out_of_service = "out_of_service"


class Train(Base):
    __tablename__ = "trains"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    train_code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    current_station_id: Mapped[int | None] = mapped_column(
        ForeignKey("stations.id", ondelete="SET NULL"), nullable=True
    )
    direction: Mapped[TrainDirection] = mapped_column(
        Enum(TrainDirection, name="train_direction"), nullable=False
    )
    occupancy_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[TrainStatus] = mapped_column(
        Enum(TrainStatus, name="train_status"),
        nullable=False,
        default=TrainStatus.at_station,
    )
    last_updated: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=True)

    current_station = relationship("Station", back_populates="trains", lazy="noload")
    schedules = relationship("Schedule", back_populates="train", lazy="noload")
