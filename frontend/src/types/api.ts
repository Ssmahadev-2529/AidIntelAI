export interface CurrencySummaryItem {
  currency: string;
  comparable_activities: number;
  comparable_budget_2015_2026: number;
  comparable_disbursement_2015_2026: number;
  comparable_funding_gap: number;
  comparable_utilization_pct: number | null;
  unbudgeted_tx_activities: number;
  unbudgeted_disbursement_2015_2026: number;
  out_of_window_budget_all_activities: number;
  total_effective_budget_all_years: number;
  total_net_disbursement_2015_2026: number;
}

export interface StatusBreakdownItem {
  activity_status_name: string;
  activities: number;
  budget: number;
  disbursement: number;
}

export interface OverviewResponse {
  currency: string;
  year_start: number;
  year_end: number;
  comparable_window_used: string | null;
  filtered_activities: number;
  comparable_activities: number;
  unbudgeted_tx_activities: number;
  effective_budget_selected: number;
  total_net_disbursement: number;
  total_gross_disbursement: number;
  total_reversal_amount: number;
  comparable_budget: number;
  comparable_disbursement: number;
  comparable_funding_gap: number;
  comparable_utilization_pct: number | null;
  unbudgeted_disbursement: number;
  status_breakdown: StatusBreakdownItem[];
  all_currency_overview: CurrencySummaryItem[];
}

export interface CountryItem {
  country_code: string;
  currency: string;
  activity_count: number;
  weighted_budget: number;
  weighted_net_disbursement: number;
  weighted_gross_disbursement: number;
  unweighted_budget_exposure: number;
  unweighted_disbursement_exposure: number;
}

export interface MultiCountrySplitItem {
  scope: string;
  activities: number;
  gross_budget: number;
  gross_disbursement: number;
  india_weighted_budget: number;
  india_weighted_disbursement: number;
}

export interface CountriesResponse {
  currency: string;
  year_start: number;
  year_end: number;
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  multi_country_split: MultiCountrySplitItem[];
  items: CountryItem[];
}

export interface PaginatedResponse<T> {
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  items: T[];
}

export interface SectorItem {
  sector_code: string;
  sector_name: string;
  sector_vocabulary: string;
  currency: string;
  activity_count: number;
  weighted_budget: number;
  weighted_net_disbursement: number;
  weighted_in_budget: number;
  weighted_in_disbursement: number;
  comparable_budget: number;
  comparable_disbursement: number;
  comparable_funding_gap: number;
  utilization_pct: number | null;
}

export interface DonorItem {
  reporting_org_ref: string;
  reporting_org_name: string;
  currency: string;
  activity_count: number;
  comparable_activities: number;
  tx_count: number;
  reversal_count: number;
  effective_budget: number;
  comparable_budget: number;
  comparable_disbursement: number;
  comparable_funding_gap: number | null;
  utilization_pct: number | null;
  gross_disbursement: number;
  reversal_amount: number;
  net_disbursement: number;
}

export interface BudgetRecordItem {
  iati_identifier: string;
  title_narrative: string | null;
  reporting_org_ref: string | null;
  reporting_org_name: string | null;
  activity_status_name: string | null;
  primary_sector_name: string | null;
  recipient_country_code: string | null;
  currency: string;
  total_effective_budget: number;
  aligned_budget_2015_2026: number;
  pre_2015_budget: number;
  post_2026_budget: number;
  original_budget_2015_2026: number;
  revised_budget_2015_2026: number;
  effective_budget_selected_window: number;
}

export interface DisbursementRecordItem {
  iati_identifier: string;
  title_narrative: string | null;
  reporting_org_ref: string | null;
  reporting_org_name: string | null;
  activity_status_name: string | null;
  primary_sector_name: string | null;
  recipient_country_code: string | null;
  currency: string;
  tx_count: number;
  reversal_count: number;
  gross_disbursement: number;
  reversal_amount: number;
  net_disbursement: number;
}

export interface FundingGapItem {
  iati_identifier: string;
  title_narrative: string | null;
  reporting_org_ref: string | null;
  reporting_org_name: string | null;
  activity_status_name: string | null;
  primary_sector_name: string | null;
  currency: string;
  comparability_status: string;
  comparable_budget: number;
  comparable_disbursement: number;
  funding_gap: number;
  utilization_pct: number | null;
}

export interface FundingGapsResponse {
  currency: string;
  year_start: number;
  year_end: number;
  comparable_window_used: string | null;
  total_comparable: number;
  total_unbudgeted: number;
  comparable_budget_sum: number;
  comparable_disbursement_sum: number;
  comparable_funding_gap_sum: number;
  comparable_utilization_pct: number | null;
  unbudgeted_disbursement_sum: number;
  page: number;
  page_size: number;
  total_pages: number;
  items: FundingGapItem[];
  unusual_patterns: Record<string, any>[];
}

export interface YearlyTrendItem {
  year: number;
  currency: string;
  in_aligned_window: boolean;
  active_projects: number;
  effective_budget: number;
  original_budget: number;
  revised_budget: number;
  gross_disbursement: number;
  reversal_amount: number;
  net_disbursement: number;
  yoy_disbursement_change_pct: number | null;
}

export interface RootCauseFindingCard {
  id: string;
  title: string;
  identified_pattern: string;
  supporting_evidence: string;
  relevant_amount: number | null;
  currency: string;
  scope_entities: string;
  possible_explanation: string;
  limitations: string;
  evidence_strength: string;
}

export interface RootCausesResponse {
  currency: string;
  findings: RootCauseFindingCard[];
  period_mismatch: Record<string, any>[];
  budget_revisions: Record<string, any>[];
  schedule_delays: Record<string, any>[];
  activity_status: Record<string, any>[];
  unbudgeted_donors: Record<string, any>[];
  reversals_by_donor: Record<string, any>[];
  multicountry_effects: Record<string, any>[];
}

export interface DataQualityResponse {
  validation_summary: Record<string, any>;
  cleaning_summary: Record<string, any>;
  reconciliation_summary: Record<string, any>;
  join_feasibility: Record<string, any>;
}

export interface ActivityListItem {
  iati_identifier: string;
  title_narrative: string | null;
  reporting_org_ref: string | null;
  reporting_org_name: string | null;
  activity_status_code: string | null;
  activity_status_name: string | null;
  recipient_country_code: string | null;
  is_multi_country: boolean | null;
  in_country_pct: number | null;
  primary_sector_code: string | null;
  primary_sector_name: string | null;
  currency: string;
  comparability_status: string;
  aligned_budget_2015_2026: number;
  net_disbursement_2015_2026: number;
  aligned_funding_gap: number | null;
  aligned_utilization_pct: number | null;
}

export interface ActivityDetailResponse {
  activity: Record<string, any>;
  currencies: Record<string, any>[];
  countries: Record<string, any>[];
  sectors: Record<string, any>[];
  yearly_series: Record<string, any>[];
  budget_lines_sample: Record<string, any>[];
  budget_lines_total: number;
  transaction_lines_sample: Record<string, any>[];
  transaction_lines_total: number;
}

export interface FxCurrencyRow {
  currency: string;
  native_budget_total: number;
  native_net_disbursement_total: number;
  converted_budget_usd: number;
  converted_disbursement_usd: number;
  unconverted_budget_native: number;
  unconverted_disbursement_native: number;
  rate_covered_rows: number;
  total_rows: number;
  coverage_pct: number;
}

export interface FxConvertedSummaryResponse {
  year_start: number;
  year_end: number;
  methodology: string;
  source_metadata: Record<string, any>;
  converted_usd_budget_subtotal: number;
  converted_usd_net_disbursement_subtotal: number;
  currencies: FxCurrencyRow[];
  unconverted_remainders: {
    currency: string;
    year: number;
    unconverted_budget_native: number;
    unconverted_disbursement_native: number;
    reason: string;
  }[];
}

export interface MlAnomaliesResponse {
  currency: string;
  method: string;
  total_evaluated: number;
  flagged_count: number;
  flagged_share_pct: number;
  anomalies: {
    iati_identifier: string;
    title_narrative: string | null;
    reporting_org_name: string | null;
    comparability_status: string;
    aligned_budget_2015_2026: number;
    net_disbursement_2015_2026: number;
    aligned_funding_gap: number | null;
    aligned_utilization_pct: number | null;
    revision_ratio: number;
    reversal_ratio: number;
    anomaly_score: number;
    reasons: string[];
  }[];
  unusual_donors: {
    reporting_org_ref: string;
    reporting_org_name: string;
    total_activities: number;
    flagged_activities: number;
    flagged_disbursement: number;
    avg_anomaly_score: number;
    flagged_rate_pct: number;
  }[];
  disclaimer: string;
}

export interface MlForecastResponse {
  currency: string;
  is_estimate: boolean;
  label: string;
  train_window: string;
  test_window: string;
  selected_model: string;
  selected_test_rmse_per_activity?: number;
  aggregate_annual_rmse?: number;
  evaluation: { model: string; mae: number; rmse: number; r2: number; n: number }[];
  historical: {
    year: number;
    active_projects: number;
    scheduled_budget: number;
    actual_net_disbursement: number;
  }[];
  forecasts: {
    year: number;
    is_estimate: boolean;
    model_used: string;
    predicted_disbursement: number;
    ci_90_lower: number;
    ci_90_upper: number;
    scheduled_budget: number;
    estimated_funding_gap: number;
  }[];
  methodology_note: string;
}
