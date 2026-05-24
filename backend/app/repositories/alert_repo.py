from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert, AlertSeverity, AlertType
from app.repositories.base_repo import BaseRepository


class AlertRepository(BaseRepository[Alert]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Alert, session)

    async def list_filtered(
        self,
        is_resolved: bool = False,
        severity: AlertSeverity | None = None,
        alert_type: AlertType | None = None,
        limit: int = 50,
    ) -> Sequence[Alert]:
        stmt = (
            select(Alert)
            .options(selectinload(Alert.station))
            .where(Alert.is_resolved.is_(is_resolved))
            .order_by(Alert.created_at.desc())
            .limit(limit)
        )
        if severity:
            stmt = stmt.where(Alert.severity == severity)
        if alert_type:
            stmt = stmt.where(Alert.type == alert_type)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_with_station(self, alert_id: int) -> Alert | None:
        result = await self.session.execute(
            select(Alert)
            .options(selectinload(Alert.station))
            .where(Alert.id == alert_id)
        )
        return result.scalar_one_or_none()

    async def resolve(self, alert: Alert) -> Alert:
        alert.is_resolved = True
        alert.resolved_at = datetime.now(timezone.utc)
        self.session.add(alert)
        await self.session.flush()
        await self.session.refresh(alert)
        return alert

    async def count_active(self) -> int:
        from sqlalchemy import func
        result = await self.session.execute(
            select(func.count()).select_from(Alert).where(Alert.is_resolved.is_(False))
        )
        return result.scalar_one()
