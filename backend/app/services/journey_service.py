import json
from typing import Sequence

import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestException, NotFoundException
from app.repositories.station_repo import StationRepository
from app.schemas.journey import ETAResponse, JourneyPlanRequest, JourneyPlanResponse
from app.websocket.simulation import REDIS_SIM_KEY

# Fare table from API_CONTRACTS.md
_FARE_TABLE: list[tuple[int, int]] = [
    (2,  10),
    (5,  20),
    (8,  30),
    (12, 40),
    (17, 50),
    (999, 60),
]

# Minutes per stop (3 min travel + ~0.5 min dwell averaged)
_MINUTES_PER_STOP = 3


def _calculate_fare(stops: int) -> int:
    for max_stops, fare in _FARE_TABLE:
        if stops <= max_stops:
            return fare
    return 60


class JourneyService:

    def __init__(self, session: AsyncSession, redis: aioredis.Redis) -> None:
        self._station_repo = StationRepository(session)
        self._redis = redis

    async def _get_all_stations_ordered(self):
        return await self._station_repo.list_ordered(active_only=True)

    async def plan(self, payload: JourneyPlanRequest) -> JourneyPlanResponse:
        stations = await self._get_all_stations_ordered()
        station_map = {s.name: s for s in stations}

        from_st = station_map.get(payload.from_station)
        to_st   = station_map.get(payload.to_station)

        if not from_st:
            raise NotFoundException(f"Station '{payload.from_station}' not found")
        if not to_st:
            raise NotFoundException(f"Station '{payload.to_station}' not found")

        from_idx = from_st.sequence_order
        to_idx   = to_st.sequence_order

        if from_idx == to_idx:
            raise BadRequestException("from_station and to_station must be different")

        direction = "tripunithura" if to_idx > from_idx else "aluva"
        stops = abs(to_idx - from_idx)

        # Build intermediate stations list (excludes from and to)
        ordered = sorted(stations, key=lambda s: s.sequence_order)
        lo, hi = min(from_idx, to_idx), max(from_idx, to_idx)
        intermediate = [
            s.name for s in ordered
            if lo < s.sequence_order < hi
        ]

        return JourneyPlanResponse(
            from_station=payload.from_station,
            to_station=payload.to_station,
            stops=stops,
            duration_minutes=stops * _MINUTES_PER_STOP,
            fare_inr=_calculate_fare(stops),
            intermediate_stations=intermediate,
            direction=direction,
        )

    async def get_eta(self, station_name: str, direction: str) -> ETAResponse:
        """
        Finds the nearest approaching train at a station in a given direction.
        Reads live simulation state from Redis.
        """
        stations = await self._get_all_stations_ordered()
        station_map = {s.name: s for s in stations}

        target = station_map.get(station_name)
        if not target:
            raise NotFoundException(f"Station '{station_name}' not found")

        target_idx = target.sequence_order
        dir_int = 1 if direction == "tripunithura" else -1

        # Load live simulation state
        raw = await self._redis.get(REDIS_SIM_KEY)
        if not raw:
            raise NotFoundException("No trains currently running")

        trains = json.loads(raw)

        # Filter trains moving in the right direction
        candidates = [t for t in trains if t["direction"] == dir_int and t["status"] != "out_of_service"]

        if not candidates:
            raise NotFoundException(f"No trains running in direction '{direction}'")

        # Find nearest train that hasn't passed the target station yet
        best = None
        best_distance = float("inf")

        for train in candidates:
            t_idx = train["station_index"]
            if dir_int == 1:
                # Tripunithura-bound: train must be at or before target
                if t_idx <= target_idx:
                    dist = target_idx - t_idx
                    if train["status"] == "moving":
                        dist -= train["progress"] / 100.0
                    if 0 <= dist < best_distance:
                        best_distance = dist
                        best = train
            else:
                # Aluva-bound: train must be at or after target
                if t_idx >= target_idx:
                    dist = t_idx - target_idx
                    if train["status"] == "moving":
                        dist -= train["progress"] / 100.0
                    if 0 <= dist < best_distance:
                        best_distance = dist
                        best = train

        if not best:
            raise NotFoundException(f"No approaching train found at '{station_name}' towards '{direction}'")

        eta_minutes = max(0, round(best_distance * _MINUTES_PER_STOP))

        # Station name lookup for current train position
        from app.websocket.simulation import _STATION_NAMES
        current_station = _STATION_NAMES[best["station_index"]] if 0 <= best["station_index"] < len(_STATION_NAMES) else "Unknown"

        return ETAResponse(
            station=station_name,
            direction=direction,
            next_train_id=best["train_id"],
            eta_minutes=eta_minutes,
            current_train_station=current_station,
        )
