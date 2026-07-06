"""FastAPI application entrypoint.

Wires together configuration, logging, CORS, and the API routers, and exposes
the ASGI ``app`` object used by Uvicorn.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routers import chat, documents, health, settings
from backend.config import get_settings
from backend.utils.logger import configure_logging, get_logger

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Application startup / shutdown hook."""
    app_settings = get_settings()
    configure_logging(app_settings.log_level)
    logger = get_logger(__name__)
    logger.info("Starting %s (%s)", app_settings.app_name, app_settings.environment)
    app_settings.ensure_directories()
    yield
    logger.info("Shutting down")


def create_app() -> FastAPI:
    """Application factory."""
    app_settings = get_settings()

    app = FastAPI(
        title=app_settings.app_name,
        version="1.0.0",
        description="A multi-file Retrieval-Augmented Generation query system.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix=API_PREFIX)
    app.include_router(documents.router, prefix=API_PREFIX)
    app.include_router(chat.router, prefix=API_PREFIX)
    app.include_router(settings.router, prefix=API_PREFIX)

    @app.get("/")
    def root() -> dict[str, str]:
        return {"name": app_settings.app_name, "docs": "/docs"}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    config = get_settings()
    uvicorn.run("backend.main:app", host=config.host, port=config.port, reload=True)
