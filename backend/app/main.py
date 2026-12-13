"""FastAPI application entry point for AIDINTEL."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.app.api import (
    routes_activities,
    routes_analytics,
    routes_auth,
    routes_development,
    routes_fx,
    routes_health,
    routes_ingestion,
    routes_intelligence,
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
    allow_origin_regex=settings.cors_origin_regex,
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
app.include_router(routes_development.router, prefix="/api")
app.include_router(routes_intelligence.router, prefix="/api")

# Serve compiled React production bundle (single-port production deployment)
_DIST_DIR = settings.base_dir / "frontend" / "dist"
if (_DIST_DIR / "index.html").is_file():
    _ASSETS_DIR = _DIST_DIR / "assets"
    if _ASSETS_DIR.is_dir():
        app.mount("/assets", StaticFiles(directory=str(_ASSETS_DIR)), name="frontend-assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")
        if full_path:
            candidate = (_DIST_DIR / full_path).resolve()
            if candidate.is_relative_to(_DIST_DIR.resolve()) and candidate.is_file():
                return FileResponse(str(candidate))
        return FileResponse(str(_DIST_DIR / "index.html"))
else:
    @app.get("/", include_in_schema=False)
    async def api_root():
        return {
            "service": settings.app_name,
            "version": settings.app_version,
            "status": "ok",
            "health": "/api/health",
            "docs": "/docs",
        }
