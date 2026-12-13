"""Health and currency metadata endpoints with genuine dependency checks."""

from typing import List

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import text

from backend.app.core.config import settings
from backend.app.core.database import engine
from backend.app.schemas.common import CurrencySummaryItem, HealthResponse
from backend.app.services.analytics_service import get_currencies_summary
from backend.app.services.data_store import DataStore, get_data_store
from backend.app.services.fx_service import load_fx_table

router = APIRouter(tags=["System & Currencies"])


@router.get("/health", response_model=HealthResponse, summary="Backend health & loaded datasets")
def health_check(response: Response, store: DataStore = Depends(get_data_store)) -> HealthResponse:
    core_tables = [
        store.clean_activity,
        store.clean_countries,
        store.clean_sectors,
        store.clean_budgets,
        store.clean_transactions,
        store.act_summary,
        store.fact_cy,
    ]
    processed_loaded = sum(1 for df in core_tables if not df.empty)
    output_loaded = sum(1 for df in store.out_tables.values() if not df.empty)
    fx_ok = not load_fx_table().empty

    db_backend = "postgresql" if "postgresql" in engine.dialect.name else engine.dialect.name
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as exc:
        db_status = f"error: {exc.__class__.__name__}"

    all_ok = (
        db_status == "connected"
        and processed_loaded == 7
        and output_loaded == len(store.out_tables)
        and len(store.available_currencies) > 0
    )
    if not all_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return HealthResponse(
        status="ok" if all_ok else "degraded",
        app_name=settings.app_name,
        version=settings.app_version,
        processed_tables_loaded=processed_loaded,
        output_tables_loaded=output_loaded,
        available_currencies=store.available_currencies,
        aligned_window=f"{settings.aligned_start_year}-{settings.aligned_end_year}",
        spark_rerun_required=False,
        database_status=db_status,
        database_backend=db_backend,
        fx_rates_loaded=fx_ok,
    )


@router.get("/currencies", response_model=List[CurrencySummaryItem], summary="List all 16 native currencies")
def list_currencies(store: DataStore = Depends(get_data_store)):
    return get_currencies_summary(store)
