from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

from app.api.v1.router import v1_router
from app.config import get_settings
from app.core.events import lifespan
from app.core.exceptions import register_exception_handlers
from app.core.middleware import register_middleware
from app.websocket.router import router as ws_router

settings = get_settings()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
    )

    register_middleware(app)
    register_exception_handlers(app)

    # REST API — all routes under /api/v1
    app.include_router(v1_router, prefix=settings.api_prefix)

    # WebSocket routes — mounted at /ws per API contract
    # Results in: /ws/live-trains, /ws/alerts, /ws/dashboard
    app.include_router(ws_router, prefix="/ws")

    return app


app = create_app()
