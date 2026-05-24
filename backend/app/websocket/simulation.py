"""
Train simulation engine.

Mirrors the simulation logic from script.js exactly:
- 6 trains on the Blue Line (25 stations, sequence_order 0–24)
- Each train has: current_station_index, direction, status, progress, occupancy
- Tick every 500ms:
    - At-station trains have 40% chance to depart each tick
    - Moving trains advance progress by SPEED units
    - At progress >= 100: move to next station, set at_station
    - At terminal stations: reverse direction
- State stored in Redis hash `sim:trains` for persistence across restarts
- Publishes train_positions event to Redis pub/sub after each tick
"""
import asyncio
import json
import random
from datetime import datetime, timezone

import redis.asyncio as aioredis

from app.config import get_settings
from app.core.logging import get_logger
from app.websocket.broadcaster import publish_train_positions

logger = get_logger(__name__)
settings = get_settings()

TICK_INTERVAL = 0.5          # seconds between simulation ticks
PROGRESS_SPEED = 5           # progress units per tick (100 = full segment)
DEPART_PROBABILITY = 0.15    # probability an at-station train departs each tick (~3s dwell time)
TOTAL_STATIONS = 25          # sequence_order 0–24

REDIS_SIM_KEY          = "sim:trains"
REDIS_TRAIN_COUNT_KEY  = "system:active_train_count"
DEFAULT_TRAIN_COUNT    = 6

# Initial train state — 3 southbound (tripunithura) evenly spaced, 3 northbound (aluva) evenly spaced
# direction: 1 = tripunithura (south), -1 = aluva (north)
_INITIAL_TRAINS: list[dict] = [
    {"train_id": "KM-101", "station_index": 0,  "direction": 1,  "status": "at_station", "progress": 0, "occupancy": 45},
    {"train_id": "KM-103", "station_index": 8,  "direction": 1,  "status": "moving",     "progress": 50, "occupancy": 62},
    {"train_id": "KM-105", "station_index": 16, "direction": 1,  "status": "moving",     "progress": 25, "occupancy": 38},
    {"train_id": "KM-202", "station_index": 24, "direction": -1, "status": "at_station", "progress": 0, "occupancy": 55},
    {"train_id": "KM-204", "station_index": 16, "direction": -1, "status": "moving",     "progress": 50, "occupancy": 41},
    {"train_id": "KM-206", "station_index": 8,  "direction": -1, "status": "moving",     "progress": 25, "occupancy": 73},
]

# Station names indexed by sequence_order — matches station seed data
_STATION_NAMES: list[str] = [
    "Aluva", "Pulinchodu", "Companypady", "Ambattukavu", "Muttom",
    "Kalamassery", "Cochin University", "Pathadipalam", "Edapally",
    "Changampuzha Park", "Palarivattom", "JLN Stadium", "Kaloor",
    "Town Hall", "M.G Road", "Maharaja's College", "Ernakulam South",
    "Kadavanthra", "Elamkulam", "Vyttila", "Thaikoodam", "Petta",
    "Vadakkekotta", "SN Junction", "Tripunithura Terminal",
]

_simulation_task: asyncio.Task | None = None


def _tick(trains: list[dict]) -> list[dict]:
    """
    Advances simulation state by one tick.
    Pure function — takes current state, returns next state.
    """
    for train in trains:
        if train["status"] == "at_station":
            if random.random() < DEPART_PROBABILITY:
                train["status"] = "moving"
                train["progress"] = 0
                # Occupancy changes only on departure (passengers board/alight).
                # Small realistic delta: ±3% max, biased toward current level.
                delta = random.randint(-3, 3)
                train["occupancy"] = max(15, min(92, train["occupancy"] + delta))
        else:
            train["progress"] += PROGRESS_SPEED
            if train["progress"] >= 100:
                # Arrive at next station
                next_index = train["station_index"] + train["direction"]

                # Reverse at terminals before updating index
                if next_index >= TOTAL_STATIONS - 1:
                    train["direction"] = -1
                    next_index = TOTAL_STATIONS - 1
                elif next_index <= 0:
                    train["direction"] = 1
                    next_index = 0

                train["station_index"] = next_index
                train["status"] = "at_station"
                train["progress"] = 0

    return trains


def _to_ws_payload(trains: list[dict]) -> list[dict]:
    """Converts internal simulation state to the WS contract payload shape."""
    result = []
    for t in trains:
        idx = t["station_index"]
        direction_str = "tripunithura" if t["direction"] == 1 else "aluva"
        result.append({
            "train_id": t["train_id"],
            "station": _STATION_NAMES[idx] if 0 <= idx < TOTAL_STATIONS else None,
            "direction": direction_str,
            "occupancy": t["occupancy"],
            "status": t["status"],
            "progress": t["progress"] if t["status"] == "moving" else 0,
        })
    return result

async def _get_target_train_count(redis: aioredis.Redis) -> int:
    """Reads admin-approved train count from Redis, falls back to default."""
    try:
        raw = await redis.get(REDIS_TRAIN_COUNT_KEY)
        if raw:
            return max(1, min(50, int(raw)))
    except Exception:
        pass
    return DEFAULT_TRAIN_COUNT


def _make_train(train_id: str, station_index: int, direction: int) -> dict:
    return {
        "train_id": train_id,
        "station_index": station_index,
        "direction": direction,
        "status": "at_station",
        "progress": 0,
        "occupancy": random.randint(30, 70),
    }


def _scale_trains(trains: list[dict], target: int) -> list[dict]:
    """
    Grows or shrinks the train list to match `target`.
    - Add: evenly space new trains across the 25-station line.
    - Remove: drop from the end of the list.
    """
    current = len(trains)
    if current == target:
        return trains

    if target > current:
        for i in range(current, target):
            # Alternate direction and spread evenly
            direction = 1 if i % 2 == 0 else -1
            station_index = (i * (TOTAL_STATIONS // target)) % TOTAL_STATIONS
            train_id = f"KM-{300 + i}"
            trains.append(_make_train(train_id, station_index, direction))
    else:
        trains = trains[:target]

    return trains


async def _load_state(redis: aioredis.Redis) -> list[dict]:
    """Loads simulation state from Redis, or seeds with initial state."""
    raw = await redis.get(REDIS_SIM_KEY)
    if raw:
        return json.loads(raw)
    return [dict(t) for t in _INITIAL_TRAINS]


async def _save_state(redis: aioredis.Redis, trains: list[dict]) -> None:
    await redis.set(REDIS_SIM_KEY, json.dumps(trains), ex=3600)


async def _run_simulation() -> None:
    """Main simulation loop — runs indefinitely until cancelled."""
    redis_client = aioredis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True,
    )
    try:
        trains = await _load_state(redis_client)
        logger.info("Train simulation started with %d trains", len(trains))

        while True:
            target_count = await _get_target_train_count(redis_client)
            trains = _scale_trains(trains, target_count)
            trains = _tick(trains)
            await _save_state(redis_client, trains)
            await publish_train_positions(redis_client, _to_ws_payload(trains))
            await asyncio.sleep(TICK_INTERVAL)

    except asyncio.CancelledError:
        logger.info("Train simulation task cancelled")
    except Exception as e:
        logger.error("Simulation error: %s", e)
        raise
    finally:
        await redis_client.aclose()


def start_simulation() -> None:
    """Launches the simulation as a background asyncio task."""
    global _simulation_task
    _simulation_task = asyncio.create_task(_run_simulation())
    logger.info("Train simulation task started")


def stop_simulation() -> None:
    global _simulation_task
    if _simulation_task and not _simulation_task.done():
        _simulation_task.cancel()
        logger.info("Train simulation task stopped")


def get_current_state_sync(redis_client: aioredis.Redis):
    """
    Returns the current simulation state from Redis.
    Used by GET /trains/live to serve the same state as the WS channel.
    """
    return redis_client.get(REDIS_SIM_KEY)
