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
  relevant_dataset?: string | null;
  country_sector?: string | null;
  financial_impact?: string | null;
  confidence_level?: string | null;
  recommended_investigation?: string | null;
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
    top_feature_drivers?: { feature: string; robust_abs_z: number }[];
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
  feature_importance?: { feature: string; importance_mean: number; importance_std: number; relative_share_pct: number }[];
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

export interface WdiIndicatorSpec {
  indicator_code: string;
  indicator_name: string;
  domain: string;
  unit: string;
  direction: string;
  default_weight: number;
  rationale: string;
  col_alias: string;
  observations: number;
  countries_with_data: number;
  missing_from_185_iati: number;
  year_min: number | null;
  year_max: number | null;
}

export interface DevProvenance {
  data_sources: string[];
  aligned_financial_window: string;
  wdi_observation_window: string;
  wdi_retrieved_utc: string | null;
  pyspark_processed_utc: string | null;
  country_coverage: {
    iati_recipient_countries_total: number;
    wdi_matched_countries: number;
    need_index_scored_countries: number;
    unmatched_non_wdi_territories: string[];
  };
  missing_data_policy: string;
  financial_definition_note: string;
  scope_selected: string;
  scope_limitation: string;
  aiddata_status: string;
}

export interface DevIndicatorReading {
  value: number | null;
  year: number | null;
  need_norm: number | null;
  contribution: number | null;
  unit: string;
  domain: string;
}

export interface DevCountryItem {
  country_code: string;
  iso3_code: string | null;
  country_name: string;
  region_name: string | null;
  income_level_name: string | null;
  wdi_matched: boolean;
  scope_tier: string;
  activity_count: number;
  single_country_activities: number;
  multi_country_activities: number;
  donor_count: number;
  donor_hhi: number | null;
  top_donor_ref: string | null;
  weighted_budget_usd: number;
  weighted_disbursement_usd: number;
  budget_utilization_pct: number | null;
  population: number | null;
  gdp_per_capita_usd: number | null;
  gni_per_capita_usd?: number | null;
  poverty_headcount_pct?: number | null;
  aid_per_capita_usd: number | null;
  annualized_aid_per_capita_usd: number | null;
  aid_pct_of_gdp: number | null;
  valid_indicator_count: number;
  active_weight_coverage_pct: number;
  need_index: number | null;
  dni_tier?: string | null;
  allocation_intensity_score: number | null;
  aid_alignment_score?: number | null;
  alignment_quadrant?: string | null;
  mismatch_score: number | null;
  mismatch_category: string;
  health_need_score: number | null;
  education_need_score: number | null;
  water_need_score: number | null;
  energy_infra_need_score: number | null;
  poverty_econ_need_score: number | null;
  indicators: Record<string, DevIndicatorReading>;
}

export interface DevIndicatorsResponse {
  formula: {
    step_1_direction: string;
    step_2_weighting: string;
    step_3_mismatch: string;
  };
  provenance: Record<string, any>;
  items: WdiIndicatorSpec[];
}

export interface DevNeedIndexResponse {
  scope: string;
  weights_applied: Record<string, number>;
  directions_applied: Record<string, string>;
  min_indicators_required: number;
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  summary: {
    scored_countries: number;
    insufficient_data_countries: number;
    mean_need_index: number | null;
    median_need_index: number | null;
    total_weighted_budget_usd: number;
    total_weighted_disbursement_usd: number;
    regions_available: string[];
    income_levels_available: string[];
  };
  provenance: DevProvenance;
  items: DevCountryItem[];
}

export interface DevMismatchResponse {
  scope: string;
  weights_applied: Record<string, number>;
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  category_counts: Record<string, number>;
  top_high_need_low_aid: DevCountryItem[];
  top_low_need_high_aid: DevCountryItem[];
  regional_inequality: Record<string, any>[];
  provenance: DevProvenance;
  items: DevCountryItem[];
}

export interface DevCountryAnalysisResponse {
  country: DevCountryItem;
  historical_trend: Record<string, any>[];
  sector_breakdown: Record<string, any>[];
  compare_country: DevCountryItem | null;
  compare_historical_trend: Record<string, any>[];
  weights_applied: Record<string, number>;
  provenance: DevProvenance;
}

export interface GlobalSearchResponse {
  query: string;
  countries: { code: string; label: string; need_index: number | null }[];
  donors: { ref: string; label: string }[];
  sectors: { code: string; label: string }[];
  activities: { id: string; label: string }[];
}

export interface RagAssistantResponse {
  query: string;
  generated_utc: string;
  retrieval_mode: string;
  entities_detected: { country_code: string | null; donor: string | null; sector_domain: string | null };
  answer_summary: string;
  verified_facts: string[];
  country_context: Record<string, any> | null;
  donor_context: Record<string, any> | null;
  sector_context: Record<string, any> | null;
  retrieved_documents: { source_type: string; source: string; text: string; relevance_score: number }[];
  sources_cited: string[];
  limitations: string[];
}

export interface ProposalIntelligenceResponse {
  proposal_input: {
    project_title: string;
    country_code: string;
    country_name: string;
    sector_domain: string;
    target_budget_usd: number;
  };
  country_need_context: Record<string, any>;
  historical_delivery_risks: {
    match_scope: string;
    sample_activities: number;
    major_start_delay_pct_gt_180d: number;
    unbudgeted_tx_share_pct: number;
    guidance_note: string;
  };
  recommended_donors: {
    reporting_org_ref: string;
    reporting_org_name: string;
    historical_activities: number;
    total_disbursement_usd: number;
    median_activity_disb_usd: number;
    historical_utilization_pct: number | null;
    avg_start_delay_days: number | null;
    alignment_fit_score: number;
  }[];
  recommended_implementing_partners: {
    receiver_label: string;
    activities: number;
    weighted_disbursement_usd: number;
  }[];
  concept_brief: {
    problem_statement: string;
    suggested_lfa_objectives: string[];
  };
  provenance: DevProvenance;
}

export interface ImpactMonitoringResponse {
  country: DevCountryItem;
  completion_rate_pct: number;
  total_activities: number;
  status_breakdown: Record<string, number>;
  wdi_outcome_deltas: {
    indicator_code: string;
    label: string;
    baseline_year: number;
    baseline_value: number;
    latest_year: number;
    latest_value: number;
    absolute_change: number;
    improved: boolean;
    observations: number;
  }[];
  annual_series: Record<string, any>[];
  non_causal_disclaimer: string;
  provenance: DevProvenance;
}

export interface StakeholderNetworkResponse {
  total_edges: number;
  items: {
    reporting_org_ref: string;
    reporting_org_name: string;
    provider_label: string;
    receiver_label: string;
    country_code: string;
    sector_domain: string;
    activity_count: number;
    transaction_rows: number;
    weighted_disbursement_usd: number;
    last_tx_year: number;
  }[];
  lineage: Record<string, any>;
}

export interface DevSectorAnalysisResponse {
  scope: string;
  domain_summaries: {
    sector_domain: string;
    countries_receiving_aid: number;
    total_activities: number;
    total_budget_usd: number;
    total_disbursement_usd: number;
    avg_domain_need_score: number | null;
    avg_sector_aid_per_capita_usd: number | null;
    spearman_need_vs_aid_pc: number | null;
    spearman_p_value: number | null;
    top_underserved_country_codes: string[];
  }[];
  country_sector_gaps: Record<string, any>[];
  provenance: DevProvenance;
}

export interface GlobalSearchResponse {
  query: string;
  countries: { code: string; label: string; need_index: number | null }[];
  donors: { ref: string; label: string }[];
  sectors: { code: string; label: string }[];
  activities: { id: string; label: string }[];
}

export interface RagAssistantResponse {
  query: string;
  generated_utc: string;
  retrieval_mode: string;
  entities_detected: { country_code: string | null; donor: string | null; sector_domain: string | null };
  answer_summary: string;
  verified_facts: string[];
  country_context: Record<string, any> | null;
  donor_context: Record<string, any> | null;
  sector_context: Record<string, any> | null;
  retrieved_documents: { source_type: string; source: string; text: string; relevance_score: number }[];
  sources_cited: string[];
  limitations: string[];
}

export interface ProposalIntelligenceResponse {
  proposal_input: {
    project_title: string;
    country_code: string;
    country_name: string;
    sector_domain: string;
    target_budget_usd: number;
  };
  country_need_context: Record<string, any>;
  historical_delivery_risks: {
    match_scope: string;
    sample_activities: number;
    major_start_delay_pct_gt_180d: number;
    unbudgeted_tx_share_pct: number;
    guidance_note: string;
  };
  recommended_donors: {
    reporting_org_ref: string;
    reporting_org_name: string;
    historical_activities: number;
    total_disbursement_usd: number;
    median_activity_disb_usd: number;
    historical_utilization_pct: number | null;
    avg_start_delay_days: number | null;
    alignment_fit_score: number;
  }[];
  recommended_implementing_partners: {
    receiver_label: string;
    activities: number;
    weighted_disbursement_usd: number;
  }[];
  concept_brief: {
    problem_statement: string;
    suggested_lfa_objectives: string[];
  };
  provenance: DevProvenance;
}

export interface ImpactMonitoringResponse {
  country: DevCountryItem;
  completion_rate_pct: number;
  total_activities: number;
  status_breakdown: Record<string, number>;
  wdi_outcome_deltas: {
    indicator_code: string;
    label: string;
    baseline_year: number;
    baseline_value: number;
    latest_year: number;
    latest_value: number;
    absolute_change: number;
    improved: boolean;
    observations: number;
  }[];
  annual_series: Record<string, any>[];
  non_causal_disclaimer: string;
  provenance: DevProvenance;
}

export interface StakeholderNetworkResponse {
  total_edges: number;
  items: {
    reporting_org_ref: string;
    reporting_org_name: string;
    provider_label: string;
    receiver_label: string;
    country_code: string;
    sector_domain: string;
    activity_count: number;
    transaction_rows: number;
    weighted_disbursement_usd: number;
    last_tx_year: number;
  }[];
  lineage: Record<string, any>;
}

export interface DevStatisticalAnalysisResponse {
  scope: string;
  weights_applied: Record<string, number>;
  correlation_tests: {
    test_name: string;
    method: string;
    x_variable: string;
    y_variable: string;
    sample_n: number;
    null_hypothesis: string;
    alternative_hypothesis: string;
    statistic: number | null;
    p_value: number | null;
    confidence_interval_95: number[] | null;
    significant_at_0_05: boolean;
    interpretation: string;
    limitations: string;
  }[];
  ols_regression: {
    model: string;
    sample_n: number;
    null_hypothesis?: string;
    alternative_hypothesis?: string;
    slope?: number;
    intercept?: number;
    r_value?: number;
    r_squared?: number;
    p_value?: number;
    std_err?: number;
    slope_ci_95?: number[];
    interpretation?: string;
    limitations?: string;
    error?: string;
  };
  anova_tests: {
    test_name: string;
    null_hypothesis: string;
    alternative_hypothesis: string;
    f_statistic: number;
    p_value: number;
    significant_at_0_05: boolean;
    groups: {
      group: string;
      n: number;
      mean_aid_pc_usd: number;
      median_aid_pc_usd: number;
      mean_need_index: number;
    }[];
    limitations: string;
  }[];
  indicator_correlations: {
    indicator_code: string;
    indicator_name: string;
    domain: string;
    direction: string;
    sample_n: number;
    spearman_rho: number;
    p_value: number;
    significant_at_0_05: boolean;
  }[];
  scatter_points: {
    country_code: string;
    country_name: string;
    region_name: string | null;
    income_level_name: string | null;
    need_index: number | null;
    dni_tier?: string | null;
    aid_alignment_score?: number | null;
    alignment_quadrant?: string | null;
    aid_per_capita_usd: number | null;
    log1p_aid_pc: number;
    weighted_disbursement_usd: number | null;
    mismatch_score: number | null;
    mismatch_category: string;
  }[];
  hypothesis_tests?: {
    test_type: string;
    test_name: string;
    null_hypothesis: string;
    alternative_hypothesis: string;
    sample_n: number;
    group_sizes?: Record<string, number>;
    test_statistic: number | null;
    p_value: number | null;
    significance_level: number;
    significant_at_0_05: boolean;
    confidence_interval_95?: number[] | null;
    assumption_diagnostics?: string;
    interpretation: string;
    limitations: string;
  }[];
  provenance: DevProvenance;
}

export interface PovertyAidResponse {
  scope: string;
  summary: {
    countries_analyzed: number;
    countries_with_poverty_data: number;
    high_poverty_low_aid_count: number;
    low_poverty_high_aid_count: number;
    mean_poverty_headcount_pct: number | null;
    adequacy_breakdown: Record<string, number>;
  };
  correlations: {
    sample_n?: number;
    spearman_poverty_vs_aid_pc?: number;
    spearman_p_value?: number;
    pearson_poverty_vs_log_aid_pc?: number;
    pearson_p_value?: number;
  };
  high_poverty_low_aid: Record<string, any>[];
  low_poverty_high_aid: Record<string, any>[];
  items: Record<string, any>[];
  provenance: DevProvenance;
}

export interface HealthAidResponse {
  scope: string;
  summary: {
    countries_analyzed: number;
    high_health_need_count: number;
    countries_flagged_for_investigation: number;
    total_health_disbursement_usd: number;
    mean_health_need_score: number | null;
  };
  health_correlations: {
    indicator_code: string;
    indicator_name: string;
    direction: string;
    sample_n: number;
    spearman_vs_total_aid_pc: number;
    p_value_total_aid: number;
    spearman_vs_health_aid_pc: number;
    p_value_health_aid: number;
  }[];
  flagged_countries: Record<string, any>[];
  items: Record<string, any>[];
  non_causal_note: string;
  provenance: DevProvenance;
}

export interface SparkBenchmarkRow {
  experiment_group: string;
  variant: string;
  execution_time_ms: number;
  num_partitions: number;
  spark_jobs: number;
  spark_stages: number;
  shuffle_read_bytes: number;
  shuffle_write_bytes: number;
  spill_bytes: number;
  peak_execution_memory_bytes: number;
  input_bytes: number;
  output_size_bytes: number;
  result_summary: string;
  notes: string;
}

export interface SparkPerformanceResponse {
  generated_utc?: string;
  spark_version: string;
  spark_master?: string;
  driver_memory?: string;
  default_shuffle_partitions?: number;
  storage_footprint_bytes: Record<string, number>;
  benchmarks: SparkBenchmarkRow[];
  methodology_note?: string;
}

export interface SubnationalGeoResponse {
  summary: {
    geocoded_activities: number;
    total_subnational_pins: number;
    spatial_clusters: number;
    flow_currency_rows: number;
    source?: string;
  };
  clusters_total: number;
  clusters: {
    lat_grid: number;
    lon_grid: number;
    representative_location: string;
    pin_count: number;
    activity_count: number;
    donor_count: number;
    top_sector: string | null;
    sample_donor: string | null;
    estimated_site_disbursement_usd: number;
  }[];
  flow_separation: {
    flow_category: string;
    currency: string;
    transaction_rows: number;
    activity_count: number;
    native_amount: number;
    fx_converted_usd: number | null;
  }[];
}

export interface GlobalSearchResponse {
  query: string;
  countries: { code: string; label: string; need_index: number | null }[];
  donors: { ref: string; label: string }[];
  sectors: { code: string; label: string }[];
  activities: { id: string; label: string }[];
}

export interface RagAssistantResponse {
  query: string;
  generated_utc: string;
  retrieval_mode: string;
  entities_detected: { country_code: string | null; donor: string | null; sector_domain: string | null };
  answer_summary: string;
  verified_facts: string[];
  country_context: Record<string, any> | null;
  donor_context: Record<string, any> | null;
  sector_context: Record<string, any> | null;
  retrieved_documents: { source_type: string; source: string; text: string; relevance_score: number }[];
  sources_cited: string[];
  limitations: string[];
}

export interface ProposalIntelligenceResponse {
  proposal_input: {
    project_title: string;
    country_code: string;
    country_name: string;
    sector_domain: string;
    target_budget_usd: number;
  };
  country_need_context: Record<string, any>;
  historical_delivery_risks: {
    match_scope: string;
    sample_activities: number;
    major_start_delay_pct_gt_180d: number;
    unbudgeted_tx_share_pct: number;
    guidance_note: string;
  };
  recommended_donors: {
    reporting_org_ref: string;
    reporting_org_name: string;
    historical_activities: number;
    total_disbursement_usd: number;
    median_activity_disb_usd: number;
    historical_utilization_pct: number | null;
    avg_start_delay_days: number | null;
    alignment_fit_score: number;
  }[];
  recommended_implementing_partners: {
    receiver_label: string;
    activities: number;
    weighted_disbursement_usd: number;
  }[];
  concept_brief: {
    problem_statement: string;
    suggested_lfa_objectives: string[];
  };
  provenance: DevProvenance;
}

export interface ImpactMonitoringResponse {
  country: DevCountryItem;
  completion_rate_pct: number;
  total_activities: number;
  status_breakdown: Record<string, number>;
  wdi_outcome_deltas: {
    indicator_code: string;
    label: string;
    baseline_year: number;
    baseline_value: number;
    latest_year: number;
    latest_value: number;
    absolute_change: number;
    improved: boolean;
    observations: number;
  }[];
  annual_series: Record<string, any>[];
  non_causal_disclaimer: string;
  provenance: DevProvenance;
}

export interface StakeholderNetworkResponse {
  total_edges: number;
  items: {
    reporting_org_ref: string;
    reporting_org_name: string;
    provider_label: string;
    receiver_label: string;
    country_code: string;
    sector_domain: string;
    activity_count: number;
    transaction_rows: number;
    weighted_disbursement_usd: number;
    last_tx_year: number;
  }[];
  lineage: Record<string, any>;
}

export interface DevRecommendationsResponse {
  scope: string;
  total_recommendations: number;
  recommendations: {
    id: string;
    title: string;
    priority: string;
    category: string;
    identified_issue: string;
    supporting_evidence: any;
    relevant_indicators: string[];
    contributing_factors: string[];
    hypotheses_requiring_investigation: string[];
    uncertainty_and_limitations: string;
    suggested_action: string;
  }[];
  provenance: DevProvenance;
}

export interface GlobalSearchResponse {
  query: string;
  countries: { code: string; label: string; need_index: number | null }[];
  donors: { ref: string; label: string }[];
  sectors: { code: string; label: string }[];
  activities: { id: string; label: string }[];
}

export interface RagAssistantResponse {
  query: string;
  generated_utc: string;
  retrieval_mode: string;
  entities_detected: { country_code: string | null; donor: string | null; sector_domain: string | null };
  answer_summary: string;
  verified_facts: string[];
  country_context: Record<string, any> | null;
  donor_context: Record<string, any> | null;
  sector_context: Record<string, any> | null;
  retrieved_documents: { source_type: string; source: string; text: string; relevance_score: number }[];
  sources_cited: string[];
  limitations: string[];
}

export interface ProposalIntelligenceResponse {
  proposal_input: {
    project_title: string;
    country_code: string;
    country_name: string;
    sector_domain: string;
    target_budget_usd: number;
  };
  country_need_context: Record<string, any>;
  historical_delivery_risks: {
    match_scope: string;
    sample_activities: number;
    major_start_delay_pct_gt_180d: number;
    unbudgeted_tx_share_pct: number;
    guidance_note: string;
  };
  recommended_donors: {
    reporting_org_ref: string;
    reporting_org_name: string;
    historical_activities: number;
    total_disbursement_usd: number;
    median_activity_disb_usd: number;
    historical_utilization_pct: number | null;
    avg_start_delay_days: number | null;
    alignment_fit_score: number;
  }[];
  recommended_implementing_partners: {
    receiver_label: string;
    activities: number;
    weighted_disbursement_usd: number;
  }[];
  concept_brief: {
    problem_statement: string;
    suggested_lfa_objectives: string[];
  };
  provenance: DevProvenance;
}

export interface ImpactMonitoringResponse {
  country: DevCountryItem;
  completion_rate_pct: number;
  total_activities: number;
  status_breakdown: Record<string, number>;
  wdi_outcome_deltas: {
    indicator_code: string;
    label: string;
    baseline_year: number;
    baseline_value: number;
    latest_year: number;
    latest_value: number;
    absolute_change: number;
    improved: boolean;
    observations: number;
  }[];
  annual_series: Record<string, any>[];
  non_causal_disclaimer: string;
  provenance: DevProvenance;
}

export interface StakeholderNetworkResponse {
  total_edges: number;
  items: {
    reporting_org_ref: string;
    reporting_org_name: string;
    provider_label: string;
    receiver_label: string;
    country_code: string;
    sector_domain: string;
    activity_count: number;
    transaction_rows: number;
    weighted_disbursement_usd: number;
    last_tx_year: number;
  }[];
  lineage: Record<string, any>;
}
