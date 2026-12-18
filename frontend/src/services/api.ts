import type {
  ActivityDetailResponse,
  ActivityListItem,
  BudgetRecordItem,
  CountriesResponse,
  CurrencySummaryItem,
  DataQualityResponse,
  DevCountryAnalysisResponse,
  DevIndicatorsResponse,
  DevMismatchResponse,
  DevNeedIndexResponse,
  DevRecommendationsResponse,
  DevSectorAnalysisResponse,
  DevStatisticalAnalysisResponse,
  DisbursementRecordItem,
  DonorItem,
  FundingGapsResponse,
  FxConvertedSummaryResponse,
  GlobalSearchResponse,
  HealthAidResponse,
  ImpactMonitoringResponse,
  MlAnomaliesResponse,
  MlForecastResponse,
  OverviewResponse,
  PaginatedResponse,
  PovertyAidResponse,
  ProposalIntelligenceResponse,
  RagAssistantResponse,
  RootCausesResponse,
  SectorItem,
  SparkPerformanceResponse,
  StakeholderNetworkResponse,
  SubnationalGeoResponse,
  YearlyTrendItem,
} from "../types/api";

export interface GlobalFilterParams {
  currency: string;
  year_start: number;
  year_end: number;
  country?: string;
  sector?: string;
  donor?: string;
  search?: string;
}

export const API_BASE = (import.meta.env.VITE_API_BASE_URL || "/api").replace(/\/+$/, "");

function buildQuery(params: Record<string, string | number | undefined | null>): string {
  const sp = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && String(v).trim() !== "") {
      sp.set(k, String(v));
    }
  });
  const qs = sp.toString();
  return qs ? `?${qs}` : "";
}

async function apiGet<T>(path: string, params: Record<string, string | number | undefined | null> = {}): Promise<T> {
  const token = localStorage.getItem("aidintel_token");
  const headers: Record<string, string> = {};
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const url = `${API_BASE}${path}${buildQuery(params)}`;
  let res: Response | null = null;
  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      res = await fetch(url, { headers });
      if (res.ok || ![502, 503, 504].includes(res.status) || attempt === 1) {
        break;
      }
    } catch (err) {
      if (attempt === 1) throw err;
    }
    await new Promise((r) => setTimeout(r, 1200));
  }
  if (!res) throw new Error("Network request failed");
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      // ignore non-json body
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getCurrencies: () => apiGet<CurrencySummaryItem[]>("/currencies"),
  getOverview: (f: GlobalFilterParams) => apiGet<OverviewResponse>("/overview", { ...f }),
  getCountries: (f: GlobalFilterParams, page = 1, page_size = 200) =>
    apiGet<CountriesResponse>("/countries", {
      currency: f.currency,
      year_start: f.year_start,
      year_end: f.year_end,
      sector: f.sector,
      donor: f.donor,
      search: f.search,
      page,
      page_size,
    }),
  getSectors: (f: GlobalFilterParams, page = 1, page_size = 50) =>
    apiGet<PaginatedResponse<SectorItem>>("/sectors", {
      currency: f.currency,
      year_start: f.year_start,
      year_end: f.year_end,
      country: f.country,
      sector: f.sector,
      donor: f.donor,
      search: f.search,
      page,
      page_size,
    }),
  getDonors: (f: GlobalFilterParams, page = 1, page_size = 50) =>
    apiGet<PaginatedResponse<DonorItem>>("/donors", {
      currency: f.currency,
      year_start: f.year_start,
      year_end: f.year_end,
      country: f.country,
      sector: f.sector,
      search: f.search,
      page,
      page_size,
    }),
  getBudgets: (f: GlobalFilterParams, page = 1, page_size = 50) =>
    apiGet<PaginatedResponse<BudgetRecordItem>>("/budgets", { ...f, page, page_size }),
  getDisbursements: (f: GlobalFilterParams, page = 1, page_size = 50) =>
    apiGet<PaginatedResponse<DisbursementRecordItem>>("/disbursements", { ...f, page, page_size }),
  getFundingGaps: (f: GlobalFilterParams, sort_by = "abs_gap", page = 1, page_size = 50) =>
    apiGet<FundingGapsResponse>("/funding-gaps", { ...f, sort_by, page, page_size }),
  getYearlyTrends: (f: GlobalFilterParams) => apiGet<YearlyTrendItem[]>("/yearly-trends", { ...f }),
  getRootCauses: (currency: string) => apiGet<RootCausesResponse>("/root-causes", { currency }),
  getDataQuality: () => apiGet<DataQualityResponse>("/data-quality"),
  getActivities: (f: Partial<GlobalFilterParams> & { comparability_status?: string }, page = 1, page_size = 25) =>
    apiGet<PaginatedResponse<ActivityListItem>>("/activities", {
      currency: f.currency,
      country: f.country,
      sector: f.sector,
      donor: f.donor,
      comparability_status: f.comparability_status,
      search: f.search,
      page,
      page_size,
    }),
  getActivityDetail: (id: string) =>
    apiGet<ActivityDetailResponse>(`/activities/${id.split("/").map(encodeURIComponent).join("/")}`),
  getFxConvertedSummary: (f: GlobalFilterParams) =>
    apiGet<FxConvertedSummaryResponse>("/fx/converted-summary", {
      year_start: f.year_start,
      year_end: f.year_end,
      country: f.country,
      sector: f.sector,
      donor: f.donor,
      search: f.search,
    }),
  getMlAnomalies: (currency: string, top_n = 25) =>
    apiGet<MlAnomaliesResponse>("/ml/anomalies", { currency, top_n }),
  getMlForecast: (currency: string, horizon_years = 3) =>
    apiGet<MlForecastResponse>("/ml/forecast", { currency, horizon_years }),
  getDevIndicators: (domain?: string) =>
    apiGet<DevIndicatorsResponse>("/development/indicators", { domain }),
  getDevNeedIndex: (params: Record<string, string | number | undefined>) =>
    apiGet<DevNeedIndexResponse>("/development/need-index", params),
  getDevAllocationMismatch: (params: Record<string, string | number | undefined>) =>
    apiGet<DevMismatchResponse>("/development/allocation-mismatch", params),
  getDevCountryAnalysis: (params: Record<string, string | number | undefined>) =>
    apiGet<DevCountryAnalysisResponse>("/development/country-analysis", params),
  getDevSectorAnalysis: (params: Record<string, string | number | undefined>) =>
    apiGet<DevSectorAnalysisResponse>("/development/sector-analysis", params),
  getDevStatisticalAnalysis: (params: Record<string, string | number | undefined>) =>
    apiGet<DevStatisticalAnalysisResponse>("/development/statistical-analysis", params),
  getDevRecommendations: (params: Record<string, string | number | undefined>) =>
    apiGet<DevRecommendationsResponse>("/development/recommendations", params),
  globalSearch: (q: string, limit = 6) => apiGet<GlobalSearchResponse>("/search", { q, limit }),
  getStakeholderNetwork: (params: Record<string, string | number | undefined>) =>
    apiGet<StakeholderNetworkResponse>("/network/stakeholders", params),
  queryAssistant: async (payload: { query: string; country_code?: string; donor?: string; sector_domain?: string }): Promise<RagAssistantResponse> => {
    const res = await fetch(`${API_BASE}/assistant/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      let detail = `HTTP ${res.status}`;
      try {
        const body = await res.json();
        detail = body.detail || detail;
      } catch {
        detail = (await res.text()) || detail;
      }
      throw new Error(detail);
    }
    return res.json();
  },
  getProposalAnalysis: (params: Record<string, string | number | undefined>) =>
    apiGet<ProposalIntelligenceResponse>("/proposals/analyze", params),
  getImpactMonitoring: (country_code: string) =>
    apiGet<ImpactMonitoringResponse>("/impact/monitoring", { country_code }),
  getPovertyAid: (params: Record<string, string | undefined>) =>
    apiGet<PovertyAidResponse>("/development/poverty-aid", params),
  getHealthAid: (params: Record<string, string | undefined>) =>
    apiGet<HealthAidResponse>("/development/health-aid", params),
  getSparkPerformance: () => apiGet<SparkPerformanceResponse>("/spark/performance"),
  getSubnationalGeospatial: (limit = 120, sector?: string) =>
    apiGet<SubnationalGeoResponse>("/geospatial/subnational", { limit, sector }),
};
