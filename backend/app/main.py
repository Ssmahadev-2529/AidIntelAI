"""FastAPI application entry point for AIDINTEL."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.api import (
    routes_activities,
    routes_analytics,
    routes_auth,
    routes_fx,
    routes_health,
    routes_ingestion,
    routes_ml,
    routes_reports,
)
from backend.app.core.config import settings
from backend.app.core.database import init_db
from backend.app.services.data_store import get_data_store


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Initialize metadata DB tables and preload verified Parquet/JSON store
    init_db()
    get_data_store()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "REST API exposing verified PySpark-processed IATI Development Aid analytics, "
        "preserving native currency isolation and 2015–2026 comparability boundaries."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(FileNotFoundError)
async def file_not_found_handler(_request: Request, exc: FileNotFoundError):
    return JSONResponse(status_code=503, content={"detail": f"Dataset unavailable: {exc}"})


app.include_router(routes_health.router, prefix="/api")
app.include_router(routes_auth.router, prefix="/api")
app.include_router(routes_analytics.router, prefix="/api")
app.include_router(routes_activities.router, prefix="/api")
app.include_router(routes_fx.router, prefix="/api")
app.include_router(routes_ml.router, prefix="/api")
app.include_router(routes_ingestion.router, prefix="/api")
app.include_router(routes_reports.router, prefix="/api")
