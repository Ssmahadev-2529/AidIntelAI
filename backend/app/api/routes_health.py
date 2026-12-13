"""Health and currency metadata endpoints."""

from typing import List

from fastapi import APIRouter, Depends

from backend.app.core.config import settings
from backend.app.schemas.common import CurrencySummaryItem, HealthResponse
from backend.app.services.analytics_service import get_currencies_summary
from backend.app.services.data_store import DataStore, get_data_store

router = APIRouter(tags=["System & Currencies"])


@router.get("/health", response_model=HealthResponse, summary="Backend health & loaded datasets")
def health_check(store: DataStore = Depends(get_data_store)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.app_version,
        processed_tables_loaded=7,
        output_tables_loaded=len(store.out_tables),
        available_currencies=store.available_currencies,
        aligned_window=f"{settings.aligned_start_year}-{settings.aligned_end_year}",
        spark_rerun_required=False,
    )


@router.get("/currencies", response_model=List[CurrencySummaryItem], summary="List all 16 native currencies")
def list_currencies(store: DataStore = Depends(get_data_store)):
    return get_currencies_summary(store)
