"""Machine Learning endpoints for Anomaly Detection and Chronological Disbursement Forecasting."""

from functools import lru_cache
from typing import Any, Dict

from fastapi import APIRouter, Depends, Query

from backend.app.services.analytics_service import clean_value, validate_currency
from backend.app.services.data_store import DataStore, get_data_store
from ml.anomaly_detection.detector import detect_currency_anomalies
from ml.forecasting.forecaster import forecast_currency_disbursements

router = APIRouter(prefix="/ml", tags=["Machine Learning"])


def _sanitize_nested(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: _sanitize_nested(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize_nested(v) for v in obj]
    return clean_value(obj)


@lru_cache(maxsize=32)
def _cached_anomalies(ccy: str, top_n: int) -> Dict[str, Any]:
    store = get_data_store()
    raw = detect_currency_anomalies(store.act_summary, store.clean_budgets, currency=ccy, top_n=top_n)
    return _sanitize_nested(raw)


@lru_cache(maxsize=32)
def _cached_forecast(ccy: str, horizon_years: int) -> Dict[str, Any]:
    store = get_data_store()
    raw = forecast_currency_disbursements(store.fact_cy, currency=ccy, horizon_years=horizon_years)
    return _sanitize_nested(raw)


@router.get("/anomalies")
def ml_anomalies(
    currency: str = Query(default="USD"),
    top_n: int = Query(default=25, ge=5, le=100),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    ccy = validate_currency(store, currency)
    return _cached_anomalies(ccy, top_n)


@router.get("/forecast")
def ml_forecast(
    currency: str = Query(default="USD"),
    horizon_years: int = Query(default=3, ge=1, le=5),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    ccy = validate_currency(store, currency)
    return _cached_forecast(ccy, horizon_years)
