from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from app.core.logging import get_logger, setup_logging
from app.db.session import engine

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # ── Startup ───────────────────────────────────────────────────────────────
    setup_logging()
    logger.info("Starting Kochi Metro Intelligence API...")

    # Verify database connectivity
    try:
        async with engine.connect() as conn:
            await conn.execute(__import__("sqlalchemy").text("SELECT 1"))
        logger.info("Database connection verified")
    except Exception as e:
        logger.critical("Database connection failed: %s", e)
        raise

    # Warm ML model — non-fatal if artifacts are absent
    try:
        from app.ml.model_loader import ModelLoader
        loader = await ModelLoader.get_instance()
        await loader.load()
    except Exception as e:
        logger.warning("ML model warm-up failed (prediction endpoints unavailable): %s", e)

    # Start Redis pub/sub subscriber — bridges Redis channels to WS clients
    try:
        from app.websocket.redis_subscriber import start_subscriber
        start_subscriber()
    except Exception as e:
        logger.warning("Redis subscriber failed to start: %s", e)

    # Start train simulation loop — ticks every 500ms, publishes to Redis
    try:
        from app.websocket.simulation import start_simulation
        start_simulation()
    except Exception as e:
        logger.warning("Train simulation failed to start: %s", e)

    logger.info("Application startup complete")

    yield

    # ── Shutdown ──────────────────────────────────────────────────────────────
    logger.info("Shutting down...")

    from app.websocket.simulation import stop_simulation
    from app.websocket.redis_subscriber import stop_subscriber
    stop_simulation()
    stop_subscriber()

    await engine.dispose()
    logger.info("Shutdown complete")
