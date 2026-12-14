"""Pydantic response schemas for all financial, root-cause, quality, and activity endpoints."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class StatusBreakdownItem(BaseModel):
    activity_status_name: str
    activities: int
    budget: float
    disbursement: float


class OverviewResponse(BaseModel):
    currency: str
    year_start: int
    year_end: int
    comparable_window_used: Optional[str] = None
    filtered_activities: int
    comparable_activities: int
    unbudgeted_tx_activities: int
    effective_budget_selected: float
    total_net_disbursement: float
    total_gross_disbursement: float
    total_reversal_amount: float
    comparable_budget: float
    comparable_disbursement: float
    comparable_funding_gap: float
    comparable_utilization_pct: Optional[float] = None
    unbudgeted_disbursement: float
    status_breakdown: List[StatusBreakdownItem]
    all_currency_overview: List[Dict[str, Any]]


class CountryItem(BaseModel):
    country_code: str
    currency: str
    activity_count: int
    weighted_budget: float
    weighted_net_disbursement: float
    weighted_gross_disbursement: float
    unweighted_budget_exposure: float
    unweighted_disbursement_exposure: float


class MultiCountrySplitItem(BaseModel):
    scope: str
    activities: int
    gross_budget: float
    gross_disbursement: float
    india_weighted_budget: float
    india_weighted_disbursement: float


class CountriesResponse(BaseModel):
    currency: str
    year_start: int
    year_end: int
    total: int
    page: int
    page_size: int
    total_pages: int
    multi_country_split: List[MultiCountrySplitItem]
    items: List[CountryItem]


class SectorItem(BaseModel):
    sector_code: str
    sector_name: str
    sector_vocabulary: str
    currency: str
    activity_count: int
    weighted_budget: float
    weighted_net_disbursement: float
    weighted_in_budget: float
    weighted_in_disbursement: float
    comparable_budget: float = 0.0
    comparable_disbursement: float = 0.0
    comparable_funding_gap: float = 0.0
    utilization_pct: Optional[float] = None


class DonorItem(BaseModel):
    reporting_org_ref: str
    reporting_org_name: str
    currency: str
    activity_count: int
    comparable_activities: int
    tx_count: int
    reversal_count: int
    effective_budget: float
    comparable_budget: float
    comparable_disbursement: float
    comparable_funding_gap: Optional[float] = None
    utilization_pct: Optional[float] = None
    gross_disbursement: float
    reversal_amount: float
    net_disbursement: float


class BudgetRecordItem(BaseModel):
    iati_identifier: str
    title_narrative: Optional[str] = None
    reporting_org_ref: Optional[str] = None
    reporting_org_name: Optional[str] = None
    activity_status_name: Optional[str] = None
    primary_sector_name: Optional[str] = None
    recipient_country_code: Optional[str] = None
    currency: str
    total_effective_budget: float
    aligned_budget_2015_2026: float
    pre_2015_budget: float
    post_2026_budget: float
    original_budget_2015_2026: float
    revised_budget_2015_2026: float
    effective_budget_selected_window: float


class DisbursementRecordItem(BaseModel):
    iati_identifier: str
    title_narrative: Optional[str] = None
    reporting_org_ref: Optional[str] = None
    reporting_org_name: Optional[str] = None
    activity_status_name: Optional[str] = None
    primary_sector_name: Optional[str] = None
    recipient_country_code: Optional[str] = None
    currency: str
    tx_count: int
    reversal_count: int
    gross_disbursement: float
    reversal_amount: float
    net_disbursement: float


class FundingGapItem(BaseModel):
    iati_identifier: str
    title_narrative: Optional[str] = None
    reporting_org_ref: Optional[str] = None
    reporting_org_name: Optional[str] = None
    activity_status_name: Optional[str] = None
    primary_sector_name: Optional[str] = None
    currency: str
    comparability_status: str
    comparable_budget: float
    comparable_disbursement: float
    funding_gap: float
    utilization_pct: Optional[float] = None


class FundingGapsResponse(BaseModel):
    currency: str
    year_start: int
    year_end: int
    comparable_window_used: Optional[str] = None
    total_comparable: int
    total_unbudgeted: int
    comparable_budget_sum: float
    comparable_disbursement_sum: float
    comparable_funding_gap_sum: float
    comparable_utilization_pct: Optional[float] = None
    unbudgeted_disbursement_sum: float
    page: int
    page_size: int
    total_pages: int
    items: List[FundingGapItem]
    unusual_patterns: List[Dict[str, Any]]


class YearlyTrendItem(BaseModel):
    year: int
    currency: str
    in_aligned_window: bool
    active_projects: int
    effective_budget: float
    original_budget: float
    revised_budget: float
    gross_disbursement: float
    reversal_amount: float
    net_disbursement: float
    yoy_disbursement_change_pct: Optional[float] = None


class RootCauseFindingCard(BaseModel):
    id: str
    title: str
    identified_pattern: str
    supporting_evidence: str
    relevant_amount: Optional[float] = None
    currency: str
    scope_entities: str
    possible_explanation: str
    limitations: str
    evidence_strength: str
    relevant_dataset: Optional[str] = None
    country_sector: Optional[str] = None
    financial_impact: Optional[str] = None
    confidence_level: Optional[str] = None
    recommended_investigation: Optional[str] = None


class RootCausesResponse(BaseModel):
    currency: str
    findings: List[RootCauseFindingCard]
    period_mismatch: List[Dict[str, Any]]
    budget_revisions: List[Dict[str, Any]]
    schedule_delays: List[Dict[str, Any]]
    activity_status: List[Dict[str, Any]]
    unbudgeted_donors: List[Dict[str, Any]]
    reversals_by_donor: List[Dict[str, Any]]
    multicountry_effects: List[Dict[str, Any]]


class DataQualityResponse(BaseModel):
    validation_summary: Dict[str, Any]
    cleaning_summary: Dict[str, Any]
    reconciliation_summary: Dict[str, Any]
    join_feasibility: Dict[str, Any]


class ActivityListItem(BaseModel):
    iati_identifier: str
    title_narrative: Optional[str] = None
    reporting_org_ref: Optional[str] = None
    reporting_org_name: Optional[str] = None
    activity_status_code: Optional[str] = None
    activity_status_name: Optional[str] = None
    recipient_country_code: Optional[str] = None
    is_multi_country: Optional[bool] = None
    in_country_pct: Optional[float] = None
    primary_sector_code: Optional[str] = None
    primary_sector_name: Optional[str] = None
    currency: str
    comparability_status: str
    aligned_budget_2015_2026: float
    net_disbursement_2015_2026: float
    aligned_funding_gap: Optional[float] = None
    aligned_utilization_pct: Optional[float] = None


class ActivityDetailResponse(BaseModel):
    activity: Dict[str, Any]
    currencies: List[Dict[str, Any]]
    countries: List[Dict[str, Any]]
    sectors: List[Dict[str, Any]]
    yearly_series: List[Dict[str, Any]]
    budget_lines_sample: List[Dict[str, Any]]
    budget_lines_total: int
    transaction_lines_sample: List[Dict[str, Any]]
    transaction_lines_total: int
