"""Shared Pydantic response schemas for pagination, health, and errors."""

from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    processed_tables_loaded: int
    output_tables_loaded: int
    available_currencies: List[str]
    aligned_window: str = "2015-2026"
    spark_rerun_required: bool = False
    database_status: str = "connected"
    database_backend: str = "sqlite"
    fx_rates_loaded: bool = True


class CurrencySummaryItem(BaseModel):
    currency: str
    comparable_activities: int
    comparable_budget_2015_2026: float
    comparable_disbursement_2015_2026: float
    comparable_funding_gap: float
    comparable_utilization_pct: Optional[float] = None
    unbudgeted_tx_activities: int
    unbudgeted_disbursement_2015_2026: float
    out_of_window_budget_all_activities: float
    total_effective_budget_all_years: float = 0.0
    total_net_disbursement_2015_2026: float = 0.0


class PaginatedResponse(BaseModel, Generic[T]):
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    page_size: int = Field(ge=1)
    total_pages: int = Field(ge=0)
    items: List[T]
