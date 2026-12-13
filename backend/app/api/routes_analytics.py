"""Core financial, geographic, sector, donor, root-cause, and data-quality endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query

from backend.app.schemas.analytics import (
    BudgetRecordItem,
    CountriesResponse,
    DataQualityResponse,
    DisbursementRecordItem,
    DonorItem,
    FundingGapsResponse,
    OverviewResponse,
    RootCausesResponse,
    SectorItem,
    YearlyTrendItem,
)
from backend.app.schemas.common import PaginatedResponse
from backend.app.services import analytics_service as svc
from backend.app.services.data_store import DataStore, get_data_store

router = APIRouter(tags=["Financial & Root-Cause Analytics"])


@router.get("/overview", response_model=OverviewResponse, summary="Executive KPIs for a native currency")
def overview(
    currency: str = Query("USD", description="Native ISO currency code (never mixed)"),
    year_start: int = Query(2015, ge=1990, le=2055),
    year_end: int = Query(2026, ge=1990, le=2055),
    country: Optional[str] = Query(None, description="ISO-2 recipient country filter (e.g., IN)"),
    sector: Optional[str] = Query(None, description="Primary DAC sector code or name substring"),
    donor: Optional[str] = Query(None, description="Reporting org ref or name substring"),
    search: Optional[str] = Query(None, description="IATI ID or project title substring"),
    store: DataStore = Depends(get_data_store),
):
    return svc.get_overview(store, currency, year_start, year_end, country, sector, donor, search)


@router.get("/countries", response_model=CountriesResponse, summary="Weighted country-wise aid flows")
def countries(
    currency: str = Query("USD"),
    year_start: int = Query(2015, ge=1990, le=2055),
    year_end: int = Query(2026, ge=1990, le=2055),
    sector: Optional[str] = Query(None),
    donor: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    store: DataStore = Depends(get_data_store),
):
    return svc.get_countries(store, currency, year_start, year_end, sector, donor, search, page, page_size)


@router.get("/sectors", response_model=PaginatedResponse[SectorItem], summary="Weighted OECD DAC sector funding")
def sectors(
    currency: str = Query("USD"),
    year_start: int = Query(2015, ge=1990, le=2055),
    year_end: int = Query(2026, ge=1990, le=2055),
    country: Optional[str] = Query(None),
    sector: Optional[str] = Query(None),
    donor: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    store: DataStore = Depends(get_data_store),
):
    page_df, total, total_pages = svc.get_sectors(
        store, currency, year_start, year_end, country, sector, donor, search, page, page_size
    )
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": svc.df_to_records(page_df),
    }


@router.get("/donors", response_model=PaginatedResponse[DonorItem], summary="Donor allocations & disbursements")
def donors(
    currency: str = Query("USD"),
    year_start: int = Query(2015, ge=1990, le=2055),
    year_end: int = Query(2026, ge=1990, le=2055),
    country: Optional[str] = Query(None),
    sector: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    store: DataStore = Depends(get_data_store),
):
    page_df, total, total_pages = svc.get_donors(
        store, currency, year_start, year_end, country, sector, search, page, page_size
    )
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": svc.df_to_records(page_df),
    }


@router.get("/budgets", response_model=PaginatedResponse[BudgetRecordItem], summary="Project budget allocations")
def budgets(
    currency: str = Query("USD"),
    year_start: int = Query(1990, ge=1990, le=2055),
    year_end: int = Query(2055, ge=1990, le=2055),
    country: Optional[str] = Query(None),
    sector: Optional[str] = Query(None),
    donor: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    store: DataStore = Depends(get_data_store),
):
    page_df, total, total_pages = svc.get_budgets(
        store, currency, year_start, year_end, country, sector, donor, search, page, page_size
    )
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": svc.df_to_records(page_df),
    }


@router.get(
    "/disbursements",
    response_model=PaginatedResponse[DisbursementRecordItem],
    summary="Project net/gross disbursements & reversals",
)
def disbursements(
    currency: str = Query("USD"),
    year_start: int = Query(2015, ge=1990, le=2055),
    year_end: int = Query(2026, ge=1990, le=2055),
    country: Optional[str] = Query(None),
    sector: Optional[str] = Query(None),
    donor: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    store: DataStore = Depends(get_data_store),
):
    page_df, total, total_pages = svc.get_disbursements(
        store, currency, year_start, year_end, country, sector, donor, search, page, page_size
    )
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": svc.df_to_records(page_df),
    }


@router.get("/funding-gaps", response_model=FundingGapsResponse, summary="Comparable funding gaps & utilization")
def funding_gaps(
    currency: str = Query("USD"),
    year_start: int = Query(2015, ge=1990, le=2055),
    year_end: int = Query(2026, ge=1990, le=2055),
    country: Optional[str] = Query(None),
    sector: Optional[str] = Query(None),
    donor: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("abs_gap", pattern="^(abs_gap|positive_gap|negative_gap|utilization_desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    store: DataStore = Depends(get_data_store),
):
    return svc.get_funding_gaps(
        store, currency, year_start, year_end, country, sector, donor, search, sort_by, page, page_size
    )


@router.get("/yearly-trends", response_model=List[YearlyTrendItem], summary="Annual budget & disbursement trends")
def yearly_trends(
    currency: str = Query("USD"),
    year_start: int = Query(2015, ge=1990, le=2055),
    year_end: int = Query(2026, ge=1990, le=2055),
    country: Optional[str] = Query(None),
    sector: Optional[str] = Query(None),
    donor: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    store: DataStore = Depends(get_data_store),
):
    return svc.get_yearly_trends(store, currency, year_start, year_end, country, sector, donor, search)


@router.get("/root-causes", response_model=RootCausesResponse, summary="Structured root-cause evidence tables")
def root_causes(
    currency: str = Query("USD"),
    store: DataStore = Depends(get_data_store),
):
    return svc.get_root_causes(store, currency)


@router.get("/data-quality", response_model=DataQualityResponse, summary="Validation, cleaning & reconciliation audit")
def data_quality(store: DataStore = Depends(get_data_store)):
    return svc.get_data_quality(store)
