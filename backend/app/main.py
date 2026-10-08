"""SkyGuard AI FastAPI application."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import api_router
from app.core.config import get_settings
from app.core.exceptions import SkyguardError
from app.core.logging import get_logger, setup_logging
from app.core.paths import ensure_dir, project_root
from app.db.session import init_db
from app.ml.persist import load_model

log = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    try:
        ensure_dir(project_root() / "artifacts")
    except OSError:
        log.warning("artifacts is not writable; SQLite will use SKYGUARD_DATABASE_URL or /tmp")
    init_db()
    loaded = load_model()
    log.info("SkyGuard AI started (model_loaded=%s)", loaded is not None)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title="SkyGuard AI",
        description=(
            "SIH 2026 PS 26073 — explainable anomaly detection for AWS "
            "temperature, pressure, and humidity. Sample data is synthetic."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list(),
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(api_router)

    @application.exception_handler(SkyguardError)
    async def _skyguard_error(_request: Request, exc: SkyguardError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    return application


app = create_app()
