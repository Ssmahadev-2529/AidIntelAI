"""Multi-currency FX endpoints with transparent historical rate provenance."""

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Query

from backend.app.services.data_store import DataStore, get_data_store
from backend.app.services.fx_service import get_converted_usd_summary, get_fx_rates

router = APIRouter(prefix="/fx", tags=["Multi-Currency FX"])


@router.get("/rates")
def fx_rates(currency: Optional[str] = Query(default=None, description="Optional ISO currency code filter")) -> Dict[str, Any]:
    return get_fx_rates(currency=currency)


@router.get("/converted-summary")
def fx_converted_summary(
    year_start: int = Query(default=2015, ge=1990, le=2055),
    year_end: int = Query(default=2026, ge=1990, le=2055),
    country: Optional[str] = Query(default=None),
    sector: Optional[str] = Query(default=None),
    donor: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return get_converted_usd_summary(
        store=store,
        year_start=year_start,
        year_end=year_end,
        country=country,
        sector=sector,
        donor=donor,
        search=search,
    )
