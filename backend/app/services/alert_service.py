from typing import Sequence

import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.alert import AlertSeverity, AlertType
from app.repositories.alert_repo import AlertRepository
from app.repositories.station_repo import StationRepository
from app.schemas.alert import AlertCreate, AlertResponse
from app.websocket import broadcaster


def _to_response(alert) -> AlertResponse:
    return AlertResponse(
        id=alert.id,
        type=alert.type,
        severity=alert.severity,
        message=alert.message,
        station_id=alert.station_id,
        station_name=alert.station.name if alert.station else None,
        is_resolved=alert.is_resolved,
        resolved_at=alert.resolved_at,
        created_at=alert.created_at,
    )


class AlertService:

    def __init__(self, session: AsyncSession, redis: aioredis.Redis) -> None:
        self._repo = AlertRepository(session)
        self._station_repo = StationRepository(session)
        self._redis = redis

    async def list_alerts(
        self,
        is_resolved: bool = False,
        severity: AlertSeverity | None = None,
        alert_type: AlertType | None = None,
        limit: int = 50,
    ) -> Sequence[AlertResponse]:
        alerts = await self._repo.list_filtered(is_resolved, severity, alert_type, limit)
        return [_to_response(a) for a in alerts]

    async def get_by_id(self, alert_id: int) -> AlertResponse:
        alert = await self._repo.get_with_station(alert_id)
        if not alert:
            raise NotFoundException(f"Alert with id={alert_id} not found")
        return _to_response(alert)

    async def create(self, payload: AlertCreate) -> AlertResponse:
        station_name: str | None = None
        if payload.station_id:
            station = await self._station_repo.get_or_raise(payload.station_id)
            station_name = station.name

        alert = await self._repo.create(
            type=payload.type,
            severity=payload.severity,
            message=payload.message,
            station_id=payload.station_id,
        )

        # Reload with station relationship for response
        alert = await self._repo.get_with_station(alert.id)

        # Publish WS event — non-fatal if Redis is unavailable
        try:
            await broadcaster.publish_alert_created(
                redis=self._redis,
                alert_id=alert.id,
                alert_type=alert.type.value,
                severity=alert.severity.value,
                message=alert.message,
                station_id=alert.station_id,
                station_name=station_name,
                created_at=alert.created_at,
            )
        except Exception:
            pass

        return _to_response(alert)

    async def resolve(self, alert_id: int) -> AlertResponse:
        alert = await self._repo.get_with_station(alert_id)
        if not alert:
            raise NotFoundException(f"Alert with id={alert_id} not found")

        alert = await self._repo.resolve(alert)

        try:
            await broadcaster.publish_alert_resolved(
                redis=self._redis,
                alert_id=alert.id,
                resolved_at=alert.resolved_at,
            )
        except Exception:
            pass

        return _to_response(alert)
