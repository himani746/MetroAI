"""
Broadcaster: publishes typed WS events to Redis pub/sub channels.

Services and workers call these functions to push events.
The Redis subscriber (redis_subscriber.py) picks them up and
forwards to the ConnectionManager for WS broadcast.

Flow:
    service.create_alert()
        → broadcaster.publish_alert_created(alert)
            → redis.publish(CHANNEL_ALERTS, json)
                → redis_subscriber receives
                    → manager.broadcast(channel, json)
                        → all connected WS clients
"""
import json
from datetime import datetime, timezone

import redis.asyncio as aioredis

from app.websocket.events import (
    CHANNEL_ALERTS,
    CHANNEL_DASHBOARD,
    CHANNEL_LIVE_TRAINS,
    AlertCreatedData,
    AlertCreatedEvent,
    AlertResolvedData,
    AlertResolvedEvent,
    ForecastCompletedData,
    ForecastCompletedEvent,
    HeadwayApprovedData,
    HeadwayApprovedEvent,
    HeadwayRejectedData,
    HeadwayRejectedEvent,
    SystemAlertData,
    SystemAlertEvent,
    TrainPositionData,
    TrainPositionsEvent,
)


async def publish_train_positions(
    redis: aioredis.Redis,
    trains: list[dict],
) -> None:
    """Publishes a train_positions snapshot to the live-trains Redis channel."""
    event = TrainPositionsEvent(
        data=[TrainPositionData(**t) for t in trains]
    )
    await redis.publish(CHANNEL_LIVE_TRAINS, event.model_dump_json())


async def publish_alert_created(
    redis: aioredis.Redis,
    alert_id: int,
    alert_type: str,
    severity: str,
    message: str,
    station_id: int | None,
    station_name: str | None,
    created_at: datetime,
) -> None:
    event = AlertCreatedEvent(
        data=AlertCreatedData(
            id=alert_id,
            type=alert_type,
            severity=severity,
            message=message,
            station_id=station_id,
            station_name=station_name,
            is_resolved=False,
            created_at=created_at,
        )
    )
    await redis.publish(CHANNEL_ALERTS, event.model_dump_json())


async def publish_alert_resolved(
    redis: aioredis.Redis,
    alert_id: int,
    resolved_at: datetime,
) -> None:
    event = AlertResolvedEvent(
        data=AlertResolvedData(
            id=alert_id,
            is_resolved=True,
            resolved_at=resolved_at,
        )
    )
    await redis.publish(CHANNEL_ALERTS, event.model_dump_json())


async def publish_forecast_completed(
    redis: aioredis.Redis,
    target_date: str,
    model_version: str,
    peak_hours: list[int],
    total_predicted_passengers: int,
    recommended_headway: int,
) -> None:
    event = ForecastCompletedEvent(
        data=ForecastCompletedData(
            target_date=target_date,
            model_version=model_version,
            peak_hours=peak_hours,
            total_predicted_passengers=total_predicted_passengers,
            recommended_headway=recommended_headway,
        )
    )
    await redis.publish(CHANNEL_DASHBOARD, event.model_dump_json())


async def publish_headway_approved(
    redis: aioredis.Redis,
    headway_minutes: int,
    applied_by: str,
) -> None:
    event = HeadwayApprovedEvent(
        data=HeadwayApprovedData(
            headway_minutes=headway_minutes,
            applied_by=applied_by,
            applied_at=datetime.now(timezone.utc),
        )
    )
    await redis.publish(CHANNEL_DASHBOARD, event.model_dump_json())


async def publish_headway_rejected(
    redis: aioredis.Redis,
    rejected_by: str,
) -> None:
    event = HeadwayRejectedEvent(
        data=HeadwayRejectedData(
            rejected_by=rejected_by,
            rejected_at=datetime.now(timezone.utc),
        )
    )
    await redis.publish(CHANNEL_DASHBOARD, event.model_dump_json())


async def publish_system_alert(
    redis: aioredis.Redis,
    message: str,
    severity: str = "warning",
) -> None:
    event = SystemAlertEvent(
        data=SystemAlertData(message=message, severity=severity)
    )
    await redis.publish(CHANNEL_DASHBOARD, event.model_dump_json())
