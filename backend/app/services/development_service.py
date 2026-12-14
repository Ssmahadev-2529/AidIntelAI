"""Development Need Intelligence, Allocation Mismatch, Statistical Validation, and Recommendations Service."""

import json
import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from fastapi import HTTPException
from scipy import stats

from backend.app.services.analytics_service import clean_value, df_to_records, paginate_df
from backend.app.services.data_store import DataStore
from backend.app.services.need_scoring import (
    WDI_INDICATORS,
    compute_development_need_and_mismatch_scores,
    get_indicator_catalog_dicts,
)

VALID_SCOPES = {"multi_country_co_recipient", "all_countries"}


def _validate_scope(scope: str) -> str:
    s = scope.strip().lower()
    if s not in VALID_SCOPES:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid scope '{scope}'. Expected one of {sorted(VALID_SCOPES)}",
        )
    return s


def _parse_json_dict(raw: Optional[str], param_name: str) -> Optional[Dict[str, Any]]:
    if not raw or not raw.strip():
        return None
    try:
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            raise ValueError("Expected JSON object")
        return parsed
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Invalid JSON in '{param_name}': {exc}") from exc


def _parse_weights(weights_json: Optional[str]) -> Optional[Dict[str, float]]:
    raw = _parse_json_dict(weights_json, "weights")
    if raw is None:
        return None
    cleaned: Dict[str, float] = {}
    for k, v in raw.items():
        try:
            fv = float(v)
        except (TypeError, ValueError) as exc:
            raise HTTPException(status_code=422, detail=f"Non-numeric weight for '{k}'") from exc
        if fv < 0:
            raise HTTPException(status_code=422, detail=f"Negative weight not allowed for '{k}'")
        cleaned[str(k)] = fv
    if sum(cleaned.values()) <= 0:
        raise HTTPException(status_code=422, detail="At least one indicator must have a positive weight.")
    return cleaned


def _get_scored_df(
    store: DataStore,
    weights_json: Optional[str] = None,
    min_indicators: int = 4,
    directions_json: Optional[str] = None,
) -> Tuple[pd.DataFrame, Dict[str, float], Dict[str, str]]:
    base = store.dev_tables.get("country_need_index_summary", pd.DataFrame())
    if base.empty:
        raise FileNotFoundError("Missing output/development_need/country_need_index_summary Parquet dataset.")
    weights = _parse_weights(weights_json)
    directions = _parse_json_dict(directions_json, "directions")

    if weights is None and directions is None and min_indicators == 4:
        df = base.copy()
    else:
        df = compute_development_need_and_mismatch_scores(
            base,
            weights=weights,
            min_indicators=min_indicators,
            direction_overrides={str(k): str(v) for k, v in directions.items()} if directions else None,
        )

    eff_w = {
        s.indicator_code: (
            s.default_weight if weights is None else float(weights.get(s.indicator_code, weights.get(s.col_alias, 0.0)))
        )
        for s in WDI_INDICATORS
        if s.direction != "denominator_only"
    }
    eff_d = {
        s.indicator_code: (
            str(directions.get(s.indicator_code, directions.get(s.col_alias, s.direction)))
            if directions
            else s.direction
        )
        for s in WDI_INDICATORS
        if s.direction != "denominator_only"
    }
    return df, eff_w, eff_d


def build_provenance(store: DataStore, scored_df: pd.DataFrame, scope: str) -> Dict[str, Any]:
    wdi_meta = store.wdi_metadata or {}
    pipe_meta = store.dev_pipeline_summary or {}
    phase4 = store.reports.get("phase4", {})
    embedded_tx = phase4.get("activity_embedded_tx_type_counts", [])

    total_countries = int(len(scored_df))
    wdi_matched = int(scored_df["wdi_matched"].fillna(False).sum()) if not scored_df.empty else 0
    scored_cnt = int(scored_df["need_index"].notna().sum()) if not scored_df.empty else 0

    return {
        "data_sources": [
            "IATI Datastore Clean Activity, Budgets (types 1 & 2), Transactions (type 3 Disbursements), and Embedded Activity Commitments/Expenditures",
            "World Bank WDI API v2 (15 socio-economic, poverty, and healthcare indicators + FX rate series PA.NUS.FCRF, source=2)",
        ],
        "aligned_financial_window": "2015-2026",
        "wdi_observation_window": wdi_meta.get("date_range", "2010:2025"),
        "wdi_retrieved_utc": wdi_meta.get("retrieved_utc"),
        "pyspark_processed_utc": pipe_meta.get("generated_utc"),
        "country_coverage": {
            "iati_recipient_countries_total": total_countries,
            "wdi_matched_countries": wdi_matched,
            "need_index_scored_countries": scored_cnt,
            "unmatched_non_wdi_territories": wdi_meta.get("unmatched_non_wdi_territories", []),
        },
        "missing_data_policy": wdi_meta.get(
            "missing_data_policy",
            "Missing WDI country-year observations remain null; weights re-normalize only across >=4 observed indicators.",
        ),
        "financial_definition_note": (
            "Transactions.csv contains 100% IATI type '3' Disbursements (2015-2026). Activity.csv additionally "
            "contains activity-level embedded Outgoing/Incoming Commitments ('2'/'11') and Actual Expenditures ('4'), "
            "which are separated cleanly under output/geospatial_subnational/flow_separation_by_currency."
        ),
        "activity_metadata_tx_types_summary": embedded_tx,
        "scope_selected": scope,
        "scope_limitation": (
            "All 8,215 IATI activities are India-anchored (IN); 661 multi-country activities distribute fractional country_pct "
            "shares across 184 partner countries. Co-recipient flows represent multi-country portfolio shares rather than total global ODA."
        ),
        "aiddata_status": "IATI Activity.csv subnational coordinates integrated (2,386 geocoded activities, 8,586 pins); external AidData archives not bundled.",
    }


def get_indicators_payload(store: DataStore, domain: Optional[str] = None) -> Dict[str, Any]:
    wdi_meta = store.wdi_metadata or {}
    meta_by_code = {row["indicator_code"]: row for row in wdi_meta.get("indicators", [])}
    items = []
    for spec in get_indicator_catalog_dicts():
        if domain and domain.strip().lower() != "all" and spec["domain"].lower() != domain.strip().lower():
            continue
        m = meta_by_code.get(spec["indicator_code"], {})
        items.append({
            **spec,
            "observations": m.get("observations", 0),
            "countries_with_data": m.get("countries_with_data", 0),
            "missing_from_185_iati": m.get("missing_from_185_iati", 185),
            "year_min": m.get("year_min"),
            "year_max": m.get("year_max"),
        })
    return {
        "formula": {
            "step_1_direction": (
                "Indicators with higher_is_more_need scale as (x - min) / (max - min) * 100; "
                "higher_is_less_need scale as (max - x) / (max - min) * 100 (NY.GDP.PCAP.CD uses log10(x) first)."
            ),
            "step_2_weighting": "Need Index = sum(w_i * norm_i) / sum(w_i for observed i), when valid_indicators >= min_indicators.",
            "step_3_mismatch": "Mismatch Score = Need Index - Allocation Intensity Score (-100 to +100).",
        },
        "provenance": {
            "source": wdi_meta.get("source"),
            "retrieved_utc": wdi_meta.get("retrieved_utc"),
            "date_range": wdi_meta.get("date_range"),
            "missing_data_policy": wdi_meta.get("missing_data_policy"),
        },
        "items": items,
    }


def _scope_filter(df: pd.DataFrame, scope: str) -> pd.DataFrame:
    if scope == "multi_country_co_recipient":
        return df[df["country_code"] != "IN"].copy()
    return df.copy()


def _format_country_rows(df: pd.DataFrame) -> List[Dict[str, Any]]:
    records = df_to_records(df)
    formatted: List[Dict[str, Any]] = []
    for r in records:
        ind_values = {}
        for s in WDI_INDICATORS:
            al = s.col_alias
            ind_values[s.indicator_code] = {
                "value": r.get(al),
                "year": r.get(f"{al}__yr"),
                "need_norm": r.get(f"{al}__need_norm"),
                "contribution": r.get(f"{al}__contrib"),
                "unit": s.unit,
                "domain": s.domain,
            }
        formatted.append({
            "country_code": r.get("country_code"),
            "iso3_code": r.get("iso3_code"),
            "country_name": r.get("country_name") or r.get("country_code"),
            "region_name": r.get("region_name"),
            "income_level_name": r.get("income_level_name"),
            "wdi_matched": bool(r.get("wdi_matched")),
            "scope_tier": r.get("scope_tier"),
            "activity_count": r.get("activity_count") or 0,
            "single_country_activities": r.get("single_country_activities") or 0,
            "multi_country_activities": r.get("multi_country_activities") or 0,
            "donor_count": r.get("donor_count") or 0,
            "donor_hhi": r.get("donor_hhi"),
            "top_donor_ref": r.get("top_donor_ref"),
            "weighted_budget_usd": r.get("weighted_budget_usd") or 0.0,
            "weighted_disbursement_usd": r.get("weighted_disbursement_usd") or 0.0,
            "budget_utilization_pct": r.get("budget_utilization_pct"),
            "population": r.get("SP_POP_TOTL"),
            "gdp_per_capita_usd": r.get("NY_GDP_PCAP_CD"),
            "gni_per_capita_usd": r.get("NY_GNP_PCAP_CD"),
            "poverty_headcount_pct": r.get("SI_POV_DDAY"),
            "aid_per_capita_usd": r.get("aid_per_capita_usd"),
            "annualized_aid_per_capita_usd": r.get("annualized_aid_per_capita_usd"),
            "aid_pct_of_gdp": r.get("aid_pct_of_gdp"),
            "valid_indicator_count": r.get("valid_indicator_count") or 0,
            "active_weight_coverage_pct": r.get("active_weight_coverage_pct") or 0.0,
            "need_index": r.get("need_index"),
            "dni_tier": r.get("dni_tier"),
            "allocation_intensity_score": r.get("allocation_intensity_score"),
            "aid_alignment_score": r.get("aid_alignment_score"),
            "alignment_quadrant": r.get("alignment_quadrant"),
            "mismatch_score": r.get("mismatch_score"),
            "mismatch_category": r.get("mismatch_category"),
            "health_need_score": r.get("health_need_score"),
            "education_need_score": r.get("education_need_score"),
            "water_need_score": r.get("water_need_score"),
            "energy_infra_need_score": r.get("energy_infra_need_score"),
            "poverty_econ_need_score": r.get("poverty_econ_need_score"),
            "indicators": ind_values,
        })
    return formatted


def get_need_index_payload(
    store: DataStore,
    scope: str = "multi_country_co_recipient",
    region: Optional[str] = None,
    income_level: Optional[str] = None,
    weights_json: Optional[str] = None,
    min_indicators: int = 4,
    directions_json: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> Dict[str, Any]:
    sc = _validate_scope(scope)
    scored, eff_w, eff_d = _get_scored_df(store, weights_json, min_indicators, directions_json)
    df = _scope_filter(scored, sc)

    if region and region.strip():
        rq = region.strip().lower()
        df = df[df["region_name"].fillna("").str.lower().str.contains(rq, regex=False)]
    if income_level and income_level.strip():
        iq = income_level.strip().lower()
        df = df[df["income_level_name"].fillna("").str.lower() == iq]

    df = df.sort_values(["need_index", "weighted_disbursement_usd"], ascending=[False, False], na_position="last")
    page_df, total, total_pages = paginate_df(df, page, page_size)

    return {
        "scope": sc,
        "weights_applied": eff_w,
        "directions_applied": eff_d,
        "min_indicators_required": min_indicators,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "summary": {
            "scored_countries": int(df["need_index"].notna().sum()),
            "insufficient_data_countries": int(df["need_index"].isna().sum()),
            "mean_need_index": round(float(df["need_index"].mean()), 2) if df["need_index"].notna().any() else None,
            "median_need_index": round(float(df["need_index"].median()), 2) if df["need_index"].notna().any() else None,
            "total_weighted_budget_usd": round(float(df["weighted_budget_usd"].sum()), 2),
            "total_weighted_disbursement_usd": round(float(df["weighted_disbursement_usd"].sum()), 2),
            "regions_available": sorted(scored["region_name"].dropna().unique().tolist()),
            "income_levels_available": sorted(scored["income_level_name"].dropna().unique().tolist()),
        },
        "provenance": build_provenance(store, scored, sc),
        "items": _format_country_rows(page_df),
    }


def get_allocation_mismatch_payload(
    store: DataStore,
    scope: str = "multi_country_co_recipient",
    mismatch_category: Optional[str] = None,
    region: Optional[str] = None,
    income_level: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = "mismatch_score",
    weights_json: Optional[str] = None,
    min_indicators: int = 4,
    page: int = 1,
    page_size: int = 50,
) -> Dict[str, Any]:
    sc = _validate_scope(scope)
    scored, eff_w, _ = _get_scored_df(store, weights_json, min_indicators)
    df = _scope_filter(scored, sc)

    if mismatch_category and mismatch_category.strip():
        df = df[df["mismatch_category"] == mismatch_category.strip().upper()]
    if region and region.strip():
        rq = region.strip().lower()
        df = df[df["region_name"].fillna("").str.lower().str.contains(rq, regex=False)]
    if income_level and income_level.strip():
        iq = income_level.strip().lower()
        df = df[df["income_level_name"].fillna("").str.lower() == iq]
    if search and search.strip():
        q = search.strip().lower()
        df = df[
            df["country_code"].str.lower().str.contains(q, regex=False)
            | df["country_name"].fillna("").str.lower().str.contains(q, regex=False)
        ]

    sort_col = {
        "mismatch_score": "mismatch_score",
        "need_index": "need_index",
        "aid_per_capita": "aid_per_capita_usd",
        "disbursement_usd": "weighted_disbursement_usd",
        "donor_hhi": "donor_hhi",
    }.get(sort_by, "mismatch_score")

    df = df.sort_values([sort_col, "need_index"], ascending=[False, False], na_position="last")
    page_df, total, total_pages = paginate_df(df, page, page_size)

    # Cohort quadrant breakdown (unfiltered inside selected scope for KPI cards)
    scoped_all = _scope_filter(scored, sc)
    cat_counts = scoped_all["mismatch_category"].value_counts().to_dict()
    reg_df = store.dev_tables.get("regional_inequality_summary", pd.DataFrame())

    # Top underserved & low-need-high-aid highlights inside multi-country co-recipients
    co_valid = scored[(scored["country_code"] != "IN") & scored["mismatch_score"].notna()]
    underserved = co_valid[co_valid["mismatch_category"] == "HIGH_NEED_LOW_AID_IN_PORTFOLIO"].sort_values(
        "mismatch_score", ascending=False
    ).head(10)
    over_allocated = co_valid[co_valid["mismatch_category"] == "LOW_NEED_HIGH_AID_IN_PORTFOLIO"].sort_values(
        "mismatch_score", ascending=True
    ).head(10)

    return {
        "scope": sc,
        "weights_applied": eff_w,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "category_counts": {str(k): int(v) for k, v in cat_counts.items()},
        "top_high_need_low_aid": _format_country_rows(underserved),
        "top_low_need_high_aid": _format_country_rows(over_allocated),
        "regional_inequality": df_to_records(reg_df) if not reg_df.empty else [],
        "provenance": build_provenance(store, scored, sc),
        "items": _format_country_rows(page_df),
    }


def get_country_analysis_payload(
    store: DataStore,
    country_code: str = "IN",
    compare_code: Optional[str] = None,
    weights_json: Optional[str] = None,
    min_indicators: int = 4,
) -> Dict[str, Any]:
    code = country_code.strip().upper()
    scored, eff_w, _ = _get_scored_df(store, weights_json, min_indicators)
    row_df = scored[scored["country_code"] == code]
    if row_df.empty:
        raise HTTPException(status_code=404, detail=f"Country code '{country_code}' not found in IATI dataset.")

    panel = store.dev_tables.get("country_need_and_aid_panel", pd.DataFrame())
    hist = panel[panel["country_code"] == code].sort_values("year") if not panel.empty else pd.DataFrame()
    sec_tbl = store.dev_tables.get("sector_need_mismatch", pd.DataFrame())
    ctry_secs = (
        sec_tbl[sec_tbl["country_code"] == code].sort_values("sector_disbursement_usd", ascending=False)
        if not sec_tbl.empty
        else pd.DataFrame()
    )

    compare_item = None
    compare_hist: List[Dict[str, Any]] = []
    if compare_code and compare_code.strip():
        cc = compare_code.strip().upper()
        c_df = scored[scored["country_code"] == cc]
        if c_df.empty:
            raise HTTPException(status_code=404, detail=f"Comparison country '{compare_code}' not found.")
        compare_item = _format_country_rows(c_df)[0]
        if not panel.empty:
            compare_hist = df_to_records(panel[panel["country_code"] == cc].sort_values("year"))

    return {
        "country": _format_country_rows(row_df)[0],
        "historical_trend": df_to_records(hist),
        "sector_breakdown": df_to_records(ctry_secs),
        "compare_country": compare_item,
        "compare_historical_trend": compare_hist,
        "weights_applied": eff_w,
        "provenance": build_provenance(store, scored, "all_countries" if code == "IN" else "multi_country_co_recipient"),
    }


def _fisher_ci(r: float, n: int) -> Optional[List[float]]:
    if n <= 3 or abs(r) >= 0.999999:
        return None
    z = math.atanh(r)
    se = 1.0 / math.sqrt(n - 3)
    lo = math.tanh(z - 1.96 * se)
    hi = math.tanh(z + 1.96 * se)
    return [round(lo, 4), round(hi, 4)]


def get_sector_analysis_payload(
    store: DataStore,
    scope: str = "multi_country_co_recipient",
    sector_domain: Optional[str] = None,
    country: Optional[str] = None,
) -> Dict[str, Any]:
    sc = _validate_scope(scope)
    sec_tbl = store.dev_tables.get("sector_need_mismatch", pd.DataFrame())
    scored, _, _ = _get_scored_df(store)
    if sec_tbl.empty:
        raise FileNotFoundError("Missing output/development_need/sector_need_mismatch Parquet dataset.")

    df = sec_tbl[sec_tbl["country_code"] != "IN"].copy() if sc == "multi_country_co_recipient" else sec_tbl.copy()
    if country and country.strip():
        df = df[df["country_code"] == country.strip().upper()]

    # Sector domain aggregation + Need alignment correlation across countries
    domain_summaries: List[Dict[str, Any]] = []
    for dom, grp in df.groupby("sector_domain"):
        valid = grp[grp["domain_need_score"].notna() & grp["sector_aid_per_capita_usd"].notna()].copy()
        valid_pc = valid[valid["sector_aid_per_capita_usd"] > 0]
        rho_val, rho_p = (None, None)
        if len(valid) >= 6:
            sr = stats.spearmanr(valid["domain_need_score"], valid["sector_aid_per_capita_usd"])
            if not math.isnan(float(sr.statistic)):
                rho_val = round(float(sr.statistic), 4)
                rho_p = round(float(sr.pvalue), 6)

        high_need_low_sec = grp[
            grp["domain_need_score"].notna() & (grp["domain_need_score"] >= 50.0)
        ].sort_values(["sector_aid_per_capita_usd", "domain_need_score"], ascending=[True, False])

        domain_summaries.append({
            "sector_domain": dom,
            "countries_receiving_aid": int(grp["country_code"].nunique()),
            "total_activities": int(grp["activity_count"].sum()),
            "total_budget_usd": round(float(grp["sector_budget_usd"].sum()), 2),
            "total_disbursement_usd": round(float(grp["sector_disbursement_usd"].sum()), 2),
            "avg_domain_need_score": round(float(valid["domain_need_score"].mean()), 2) if not valid.empty else None,
            "avg_sector_aid_per_capita_usd": round(float(valid_pc["sector_aid_per_capita_usd"].mean()), 4)
            if not valid_pc.empty
            else None,
            "spearman_need_vs_aid_pc": rho_val,
            "spearman_p_value": rho_p,
            "top_underserved_country_codes": high_need_low_sec["country_code"].head(5).tolist(),
        })

    domain_summaries.sort(key=lambda x: x["total_disbursement_usd"], reverse=True)

    detail_df = df.copy()
    if sector_domain and sector_domain.strip():
        sd = sector_domain.strip().lower()
        detail_df = detail_df[detail_df["sector_domain"].str.lower().str.contains(sd, regex=False)]
    detail_df = detail_df.sort_values(["domain_need_score", "sector_disbursement_usd"], ascending=[False, True], na_position="last")

    return {
        "scope": sc,
        "domain_summaries": domain_summaries,
        "country_sector_gaps": df_to_records(detail_df.head(100)),
        "provenance": build_provenance(store, scored, sc),
    }


def _corr_test_block(
    name: str,
    x: np.ndarray,
    y: np.ndarray,
    method: str,
    x_label: str,
    y_label: str,
) -> Dict[str, Any]:
    n = int(len(x))
    h0 = f"No monotonic/linear association between {x_label} and {y_label} (correlation = 0)."
    h1 = f"Statistically significant non-zero association exists between {x_label} and {y_label}."
    if n < 5 or np.std(x) == 0 or np.std(y) == 0:
        return {
            "test_name": name,
            "method": method,
            "x_variable": x_label,
            "y_variable": y_label,
            "sample_n": n,
            "null_hypothesis": h0,
            "alternative_hypothesis": h1,
            "statistic": None,
            "p_value": None,
            "confidence_interval_95": None,
            "significant_at_0_05": False,
            "interpretation": "Insufficient variance or sample size (n < 5) to compute reliable statistic.",
            "limitations": "Observational cross-country sample; missing data reduces statistical power.",
        }

    if method == "pearson":
        res = stats.pearsonr(x, y)
        stat_val, p_val = float(res.statistic), float(res.pvalue)
    else:
        res = stats.spearmanr(x, y)
        stat_val, p_val = float(res.statistic), float(res.pvalue)

    ci = _fisher_ci(stat_val, n)
    sig = p_val < 0.05
    direction = "positive" if stat_val > 0 else "negative"
    strength = "strong" if abs(stat_val) >= 0.5 else "moderate" if abs(stat_val) >= 0.3 else "weak/negligible"

    if sig:
        interp = (
            f"Reject H0 at alpha=0.05 (p={p_val:.4g}): observed {strength} {direction} association "
            f"({stat_val:.3f}) between {x_label} and {y_label}."
        )
    else:
        interp = (
            f"Fail to reject H0 at alpha=0.05 (p={p_val:.4g}): no statistically significant association "
            f"found between {x_label} and {y_label} ({stat_val:.3f})."
        )

    return {
        "test_name": name,
        "method": method,
        "x_variable": x_label,
        "y_variable": y_label,
        "sample_n": n,
        "null_hypothesis": h0,
        "alternative_hypothesis": h1,
        "statistic": round(stat_val, 4),
        "p_value": round(p_val, 6),
        "confidence_interval_95": ci,
        "significant_at_0_05": sig,
        "interpretation": interp,
        "limitations": (
            "Association never proves causality. Observed flows reflect an India-anchored IATI multi-country "
            "extract rather than total global ODA received by co-recipient countries."
        ),
    }


def get_statistical_analysis_payload(
    store: DataStore,
    scope: str = "multi_country_co_recipient",
    weights_json: Optional[str] = None,
    min_indicators: int = 4,
) -> Dict[str, Any]:
    sc = _validate_scope(scope)
    scored, eff_w, _ = _get_scored_df(store, weights_json, min_indicators)
    df = _scope_filter(scored, sc)

    valid = df[df["need_index"].notna() & df["aid_per_capita_usd"].notna() & (df["weighted_disbursement_usd"] > 0)].copy()
    valid["log1p_aid_pc"] = np.log1p(np.maximum(valid["aid_per_capita_usd"].astype(float), 0.0))

    x_need = valid["need_index"].to_numpy(dtype=float)
    y_pc = valid["aid_per_capita_usd"].to_numpy(dtype=float)
    y_log_pc = valid["log1p_aid_pc"].to_numpy(dtype=float)

    tests: List[Dict[str, Any]] = [
        _corr_test_block("Pearson r: Need Index vs. Log Aid per Capita", x_need, y_log_pc, "pearson", "Need Index (0-100)", "log1p(Aid per Capita USD)"),
        _corr_test_block("Spearman rho: Need Index vs. Aid per Capita", x_need, y_pc, "spearman", "Need Index (0-100)", "Aid per Capita USD"),
        _corr_test_block("Pearson r: Need Index vs. Linear Aid per Capita", x_need, y_pc, "pearson", "Need Index (0-100)", "Aid per Capita USD"),
    ]

    valid_gdp = valid[valid["aid_pct_of_gdp"].notna()]
    if len(valid_gdp) >= 5:
        tests.append(
            _corr_test_block(
                "Spearman rho: Need Index vs. Aid % of GDP",
                valid_gdp["need_index"].to_numpy(dtype=float),
                valid_gdp["aid_pct_of_gdp"].to_numpy(dtype=float),
                "spearman",
                "Need Index (0-100)",
                "Aid % of GDP",
            )
        )

    # OLS Regression (Need Index -> log1p(Aid per Capita))
    regression: Dict[str, Any]
    if len(valid) >= 6 and np.std(x_need) > 0:
        ols = stats.linregress(x_need, y_log_pc)
        t_crit = float(stats.t.ppf(0.975, df=len(x_need) - 2))
        se = float(ols.stderr)
        slope = float(ols.slope)
        regression = {
            "model": "OLS Linear Regression (Need Index -> log1p(Aid per Capita USD))",
            "sample_n": int(len(valid)),
            "null_hypothesis": "Regression slope beta_1 = 0 (Need Index has zero linear slope on log1p aid per capita).",
            "alternative_hypothesis": "Regression slope beta_1 != 0.",
            "slope": round(slope, 6),
            "intercept": round(float(ols.intercept), 6),
            "r_value": round(float(ols.rvalue), 4),
            "r_squared": round(float(ols.rvalue ** 2), 4),
            "p_value": round(float(ols.pvalue), 6),
            "std_err": round(se, 6),
            "slope_ci_95": [round(slope - t_crit * se, 6), round(slope + t_crit * se, 6)],
            "interpretation": (
                f"Each +10 Need Index points corresponds to {slope*10:.4f} change in log1p(aid per capita USD), "
                f"explaining {round((ols.rvalue**2)*100, 2)}% of variance (R^2={ols.rvalue**2:.4f}, p={ols.pvalue:.4g})."
            ),
            "limitations": "Linear OLS captures cross-sectional association only; omitted institutional and diplomatic factors affect aid.",
        }
    else:
        regression = {"model": "OLS Linear Regression", "sample_n": int(len(valid)), "error": "Insufficient valid rows."}

    # One-way ANOVA across Need Index Quartiles and World Bank Income Groups
    anova_results: List[Dict[str, Any]] = []
    if len(valid) >= 12 and valid["need_index"].nunique() >= 4:
        valid["need_quartile"] = pd.qcut(valid["need_index"], q=4, labels=["Q1 Low Need", "Q2 Moderate", "Q3 High", "Q4 Highest Need"], duplicates="drop")
        groups = [g["log1p_aid_pc"].to_numpy(dtype=float) for _, g in valid.groupby("need_quartile", observed=True) if len(g) >= 2]
        group_stats = [
            {
                "group": str(k),
                "n": int(len(g)),
                "mean_aid_pc_usd": round(float(g["aid_per_capita_usd"].mean()), 4),
                "median_aid_pc_usd": round(float(g["aid_per_capita_usd"].median()), 4),
                "mean_need_index": round(float(g["need_index"].mean()), 2),
            }
            for k, g in valid.groupby("need_quartile", observed=True)
        ]
        if len(groups) >= 2:
            f_res = stats.f_oneway(*groups)
            anova_results.append({
                "test_name": "One-Way ANOVA: Aid Intensity across Need Index Quartiles",
                "null_hypothesis": "Mean log1p(aid per capita USD) is equal across all Need Index quartiles.",
                "alternative_hypothesis": "At least one Need Index quartile has different mean log1p(aid per capita USD).",
                "f_statistic": round(float(f_res.statistic), 4),
                "p_value": round(float(f_res.pvalue), 6),
                "significant_at_0_05": bool(f_res.pvalue < 0.05),
                "groups": group_stats,
                "limitations": "ANOVA detects group mean differences without adjusting for donor strategic mandates or multi-country reporting rules.",
            })

    inc_groups = [
        (k, g)
        for k, g in valid.groupby("income_level_name")
        if str(k) != "Unclassified" and len(g) >= 3
    ]
    if len(inc_groups) >= 2:
        f_inc = stats.f_oneway(*[g["log1p_aid_pc"].to_numpy(dtype=float) for _, g in inc_groups])
        anova_results.append({
            "test_name": "One-Way ANOVA: Aid Intensity across World Bank Income Levels",
            "null_hypothesis": "Mean log1p(aid per capita USD) is equal across World Bank income classifications.",
            "alternative_hypothesis": "At least one income classification has different mean aid per capita.",
            "f_statistic": round(float(f_inc.statistic), 4),
            "p_value": round(float(f_inc.pvalue), 6),
            "significant_at_0_05": bool(f_inc.pvalue < 0.05),
            "groups": [
                {
                    "group": str(k),
                    "n": int(len(g)),
                    "mean_aid_pc_usd": round(float(g["aid_per_capita_usd"].mean()), 4),
                    "median_aid_pc_usd": round(float(g["aid_per_capita_usd"].median()), 4),
                    "mean_need_index": round(float(g["need_index"].mean()), 2),
                }
                for k, g in inc_groups
            ],
            "limitations": "Reflects country presence within multi-country India-anchored aid rather than total national bilateral aid.",
        })

    # Per-Indicator Spearman correlations against Aid Per Capita USD
    indicator_corrs: List[Dict[str, Any]] = []
    for spec in WDI_INDICATORS:
        if spec.direction == "denominator_only":
            continue
        col = spec.col_alias
        sub = valid[valid[col].notna()]
        if len(sub) >= 6:
            sr = stats.spearmanr(sub[col].to_numpy(dtype=float), sub["aid_per_capita_usd"].to_numpy(dtype=float))
            indicator_corrs.append({
                "indicator_code": spec.indicator_code,
                "indicator_name": spec.indicator_name,
                "domain": spec.domain,
                "direction": spec.direction,
                "sample_n": int(len(sub)),
                "spearman_rho": round(float(sr.statistic), 4),
                "p_value": round(float(sr.pvalue), 6),
                "significant_at_0_05": bool(sr.pvalue < 0.05),
            })

    scatter_points = [
        {
            "country_code": r["country_code"],
            "country_name": r["country_name"],
            "region_name": r["region_name"],
            "income_level_name": r["income_level_name"],
            "need_index": clean_value(r["need_index"]),
            "dni_tier": r.get("dni_tier"),
            "aid_alignment_score": clean_value(r.get("aid_alignment_score")),
            "alignment_quadrant": r.get("alignment_quadrant"),
            "aid_per_capita_usd": clean_value(r["aid_per_capita_usd"]),
            "log1p_aid_pc": round(float(r["log1p_aid_pc"]), 4),
            "weighted_disbursement_usd": clean_value(r["weighted_disbursement_usd"]),
            "mismatch_score": clean_value(r["mismatch_score"]),
            "mismatch_category": r["mismatch_category"],
        }
        for _, r in valid.iterrows()
    ]

    # Formal t-test, Mann-Whitney U, and Chi-square hypothesis tests (Module 5)
    hypothesis_tests: List[Dict[str, Any]] = []
    # Explicit Poverty vs Aid test (H0/H1 from specification)
    pov_sub = valid[valid["SI_POV_DDAY"].notna()]
    if len(pov_sub) >= 6:
        blk = _corr_test_block(
            "Spearman Rank Correlation: Poverty Headcount vs. Aid per Capita",
            pov_sub["SI_POV_DDAY"].to_numpy(dtype=float),
            pov_sub["aid_per_capita_usd"].to_numpy(dtype=float),
            "spearman",
            "Poverty headcount $2.15/day (%)",
            "Aid per Capita USD",
        )
        hypothesis_tests.append({
            **blk,
            "test_type": "Spearman Rank Correlation (Non-Parametric)",
            "test_statistic": blk.get("statistic"),
            "significance_level": 0.05,
            "assumption_diagnostics": "Monotonic rank test; handles extreme outliers and non-linear aid-per-capita curves cleanly.",
        })

    # 1. Independent Sample t-test (Welch with Levene variance diagnostic): High-Need (>=50) vs Low-Need (<50)
    hi_need = valid[valid["need_index"] >= 50.0]["log1p_aid_pc"].to_numpy(dtype=float)
    lo_need = valid[valid["need_index"] < 50.0]["log1p_aid_pc"].to_numpy(dtype=float)
    if len(hi_need) >= 5 and len(lo_need) >= 5:
        lev_stat, lev_p = stats.levene(hi_need, lo_need)
        eq_var = bool(lev_p >= 0.05)
        t_res = stats.ttest_ind(hi_need, lo_need, equal_var=eq_var)
        diff_mean = float(np.mean(hi_need) - np.mean(lo_need))
        se_diff = float(np.sqrt(np.var(hi_need, ddof=1) / len(hi_need) + np.var(lo_need, ddof=1) / len(lo_need)))
        dof_approx = len(hi_need) + len(lo_need) - 2
        t_crit_ci = float(stats.t.ppf(0.975, df=max(dof_approx, 1)))
        hypothesis_tests.append({
            "test_type": "Independent Sample t-test" + (" (Student)" if eq_var else " (Welch)"),
            "test_name": "Mean log1p(Aid/Capita) Difference: High Need (>=50) vs. Lower Need (<50)",
            "null_hypothesis": "H0: Mean log1p(aid per capita USD) is equal between High-Need (DNI >= 50) and Lower-Need (DNI < 50) countries.",
            "alternative_hypothesis": "H1: Mean log1p(aid per capita USD) differs significantly between High-Need and Lower-Need groups.",
            "sample_n": int(len(hi_need) + len(lo_need)),
            "group_sizes": {"high_need_n": int(len(hi_need)), "low_need_n": int(len(lo_need))},
            "test_statistic": round(float(t_res.statistic), 4),
            "p_value": round(float(t_res.pvalue), 6),
            "significance_level": 0.05,
            "significant_at_0_05": bool(t_res.pvalue < 0.05),
            "confidence_interval_95": [round(diff_mean - t_crit_ci * se_diff, 4), round(diff_mean + t_crit_ci * se_diff, 4)],
            "assumption_diagnostics": f"Levene variance equality F={lev_stat:.3f}, p={lev_p:.4f} -> equal_var={eq_var}.",
            "interpretation": (
                f"High-Need group mean log1p(aid/cap)={np.mean(hi_need):.3f} vs Lower-Need={np.mean(lo_need):.3f} "
                f"(t={t_res.statistic:.3f}, p={t_res.pvalue:.4g})."
            ),
            "limitations": "Per-capita distributions remain right-skewed even after log1p; see non-parametric Mann-Whitney U companion below.",
        })

    # 2. Mann-Whitney U Test: High Poverty (>=15%) vs Low Poverty (<15%)
    hi_pov = pov_sub[pov_sub["SI_POV_DDAY"] >= 15.0]["aid_per_capita_usd"].to_numpy(dtype=float)
    lo_pov = pov_sub[pov_sub["SI_POV_DDAY"] < 15.0]["aid_per_capita_usd"].to_numpy(dtype=float)
    if len(hi_pov) >= 5 and len(lo_pov) >= 5:
        mw_pov = stats.mannwhitneyu(hi_pov, lo_pov, alternative="two-sided")
        r_rb = 1.0 - (2.0 * float(mw_pov.statistic)) / (len(hi_pov) * len(lo_pov))
        hypothesis_tests.append({
            "test_type": "Mann-Whitney U Test (Non-Parametric)",
            "test_name": "Poverty Tier Aid Distribution: High Poverty (>=15%) vs. Low Poverty (<15%)",
            "null_hypothesis": "H0: Distribution of aid per capita USD is identically distributed across High-Poverty (>=15%) and Low-Poverty (<15%) countries.",
            "alternative_hypothesis": "H1: High-Poverty and Low-Poverty countries differ systematically in aid per capita distribution.",
            "sample_n": int(len(hi_pov) + len(lo_pov)),
            "group_sizes": {"high_poverty_n": int(len(hi_pov)), "low_poverty_n": int(len(lo_pov))},
            "test_statistic": round(float(mw_pov.statistic), 2),
            "p_value": round(float(mw_pov.pvalue), 6),
            "significance_level": 0.05,
            "significant_at_0_05": bool(mw_pov.pvalue < 0.05),
            "confidence_interval_95": None,
            "assumption_diagnostics": f"Rank-biserial effect size r={r_rb:.3f}; requires no normality assumption.",
            "interpretation": (
                f"High-Poverty median aid=${np.median(hi_pov):.4f}/cap vs Low-Poverty=${np.median(lo_pov):.4f}/cap "
                f"(U={mw_pov.statistic:.0f}, p={mw_pov.pvalue:.4g})."
            ),
            "limitations": "Only tests stochastic dominance within India-anchored multi-country shares; poverty surveys are sparse in small states.",
        })

    # 3. Mann-Whitney U Test: High Health Need (>=50) vs Lower Health Need (<50)
    hl_valid = valid[valid["health_need_score"].notna()]
    hi_hl = hl_valid[hl_valid["health_need_score"] >= 50.0]["aid_per_capita_usd"].to_numpy(dtype=float)
    lo_hl = hl_valid[hl_valid["health_need_score"] < 50.0]["aid_per_capita_usd"].to_numpy(dtype=float)
    if len(hi_hl) >= 5 and len(lo_hl) >= 5:
        mw_hl = stats.mannwhitneyu(hi_hl, lo_hl, alternative="two-sided")
        hypothesis_tests.append({
            "test_type": "Mann-Whitney U Test (Non-Parametric)",
            "test_name": "Healthcare Deficiency Aid Distribution: High Health Need (>=50) vs. Lower Health Need (<50)",
            "null_hypothesis": "H0: Aid per capita USD does not differ systematically by Healthcare Need classification.",
            "alternative_hypothesis": "H1: High Health Need countries differ significantly in aid per capita compared to Lower Health Need countries.",
            "sample_n": int(len(hi_hl) + len(lo_hl)),
            "group_sizes": {"high_health_need_n": int(len(hi_hl)), "lower_health_need_n": int(len(lo_hl))},
            "test_statistic": round(float(mw_hl.statistic), 2),
            "p_value": round(float(mw_hl.pvalue), 6),
            "significance_level": 0.05,
            "significant_at_0_05": bool(mw_hl.pvalue < 0.05),
            "confidence_interval_95": None,
            "assumption_diagnostics": "Non-parametric rank-sum comparison over right-skewed per-capita disbursements.",
            "interpretation": (
                f"High-Health-Need median aid=${np.median(hi_hl):.4f}/cap vs Lower-Health-Need=${np.median(lo_hl):.4f}/cap "
                f"(U={mw_hl.statistic:.0f}, p={mw_hl.pvalue:.4g})."
            ),
            "limitations": "Total portfolio aid per capita includes non-health infrastructure grants; see Module 2 Health Aid analysis for sector isolation.",
        })

    # 4. Chi-Square Test of Independence: World Bank Income Level x Aid Alignment Quadrant
    chi_df = valid[
        valid["income_level_name"].notna()
        & (valid["income_level_name"] != "Unclassified")
        & valid["alignment_quadrant"].notna()
        & (valid["alignment_quadrant"] != "Insufficient Data")
    ]
    if len(chi_df) >= 20:
        ct = pd.crosstab(chi_df["income_level_name"], chi_df["alignment_quadrant"])
        ct = ct.loc[ct.sum(axis=1) > 0, ct.sum(axis=0) > 0]
        if ct.shape[0] >= 2 and ct.shape[1] >= 2:
            chi2_val, chi_p, dof, ex = stats.chi2_contingency(ct)
            min_exp = float(np.min(ex))
            n_tot = float(ct.to_numpy().sum())
            k_min = max(min(ct.shape[0] - 1, ct.shape[1] - 1), 1)
            cramers_v = float(np.sqrt(chi2_val / (n_tot * k_min))) if n_tot > 0 else 0.0
            hypothesis_tests.append({
                "test_type": "Chi-Square Test of Independence",
                "test_name": "World Bank Income Group vs. Aid Alignment Quadrant",
                "null_hypothesis": "H0: Country Aid Alignment Quadrant is statistically independent of World Bank Income Classification.",
                "alternative_hypothesis": "H1: Aid Alignment Quadrant depends significantly on World Bank Income Classification.",
                "sample_n": int(n_tot),
                "group_sizes": {str(idx): int(ct.loc[idx].sum()) for idx in ct.index},
                "test_statistic": round(float(chi2_val), 4),
                "p_value": round(float(chi_p), 6),
                "significance_level": 0.05,
                "significant_at_0_05": bool(chi_p < 0.05),
                "confidence_interval_95": None,
                "assumption_diagnostics": f"dof={int(dof)}, Cramers V={cramers_v:.3f}, min expected cell count={min_exp:.2f}.",
                "interpretation": (
                    f"Chi2({int(dof)})={chi2_val:.2f}, p={chi_p:.4g}, Cramers V={cramers_v:.3f}; "
                    + ("small expected cells (<5) warrant caution." if min_exp < 5.0 else "minimum expected frequency assumption satisfied (>=5).")
                ),
                "limitations": "Quadrant cutoffs at score 50 discretize continuous indices and partially correlate with GDP/capita inside both classifications.",
            })

    return {
        "scope": sc,
        "weights_applied": eff_w,
        "correlation_tests": tests,
        "hypothesis_tests": hypothesis_tests,
        "ols_regression": regression,
        "anova_tests": anova_results,
        "indicator_correlations": indicator_corrs,
        "scatter_points": scatter_points,
        "provenance": build_provenance(store, scored, sc),
    }


def get_poverty_aid_payload(
    store: DataStore,
    scope: str = "multi_country_co_recipient",
    region: Optional[str] = None,
    income_level: Optional[str] = None,
) -> Dict[str, Any]:
    """Module 1: Poverty vs. Aid Allocation Analysis (SI.POV.DDAY, GDP/GNI/capita, Population, Income Level)."""
    sc = _validate_scope(scope)
    scored, _, _ = _get_scored_df(store)
    df = _scope_filter(scored, sc)
    if region and region.strip():
        df = df[df["region_name"].fillna("").str.lower() == region.strip().lower()]
    if income_level and income_level.strip():
        df = df[df["income_level_name"].fillna("").str.lower() == income_level.strip().lower()]

    pov_df = df[df["SI_POV_DDAY"].notna()].copy()
    hi_pov_low_aid = df[
        (df["SI_POV_DDAY"].fillna(-1) >= 20.0) & (df["alignment_quadrant"] == "High need + low funding")
    ].sort_values(["SI_POV_DDAY", "mismatch_score"], ascending=[False, False])
    lo_pov_hi_aid = df[
        (df["SI_POV_DDAY"].fillna(999) < 10.0) & (df["alignment_quadrant"] == "Low need + high funding")
    ].sort_values("aid_per_capita_usd", ascending=False)

    def _adequacy(r: pd.Series) -> str:
        if pd.isna(r.get("mismatch_score")):
            return "Insufficient Indicators"
        ms = float(r["mismatch_score"])
        if ms >= 35.0:
            return "Severely Under-Indexed"
        if ms >= 15.0:
            return "Moderately Under-Indexed"
        if ms <= -20.0:
            return "Relatively Over-Indexed"
        return "Balanced Alignment"

    df["funding_adequacy_tier"] = df.apply(_adequacy, axis=1)
    adequacy_counts = df["funding_adequacy_tier"].value_counts().to_dict()

    valid_corr = pov_df[pov_df["aid_per_capita_usd"].notna() & (pov_df["weighted_disbursement_usd"] > 0)]
    corr_stats = {}
    if len(valid_corr) >= 6:
        sp = stats.spearmanr(valid_corr["SI_POV_DDAY"].to_numpy(dtype=float), valid_corr["aid_per_capita_usd"].to_numpy(dtype=float))
        pe = stats.pearsonr(valid_corr["SI_POV_DDAY"].to_numpy(dtype=float), np.log1p(valid_corr["aid_per_capita_usd"].to_numpy(dtype=float)))
        corr_stats = {
            "sample_n": int(len(valid_corr)),
            "spearman_poverty_vs_aid_pc": round(float(sp.statistic), 4),
            "spearman_p_value": round(float(sp.pvalue), 6),
            "pearson_poverty_vs_log_aid_pc": round(float(pe.statistic), 4),
            "pearson_p_value": round(float(pe.pvalue), 6),
        }

    ranked = df.sort_values(["poverty_econ_need_score", "SI_POV_DDAY"], ascending=False, na_position="last")
    rows = [
        {
            "country_code": r["country_code"],
            "country_name": r["country_name"] or r["country_code"],
            "region_name": r["region_name"],
            "income_level_name": r["income_level_name"],
            "poverty_headcount_pct": clean_value(r["SI_POV_DDAY"]),
            "poverty_year": clean_value(r.get("SI_POV_DDAY__yr")),
            "gdp_per_capita_usd": clean_value(r["NY_GDP_PCAP_CD"]),
            "gni_per_capita_usd": clean_value(r.get("NY_GNP_PCAP_CD")),
            "population": clean_value(r["SP_POP_TOTL"]),
            "weighted_budget_usd": clean_value(r["weighted_budget_usd"]),
            "weighted_disbursement_usd": clean_value(r["weighted_disbursement_usd"]),
            "aid_per_capita_usd": clean_value(r["aid_per_capita_usd"]),
            "poverty_econ_need_score": clean_value(r["poverty_econ_need_score"]),
            "need_index": clean_value(r["need_index"]),
            "dni_tier": r.get("dni_tier"),
            "aid_alignment_score": clean_value(r.get("aid_alignment_score")),
            "alignment_quadrant": r.get("alignment_quadrant"),
            "mismatch_score": clean_value(r["mismatch_score"]),
            "funding_adequacy_tier": r["funding_adequacy_tier"],
        }
        for _, r in ranked.iterrows()
    ]

    return {
        "scope": sc,
        "summary": {
            "countries_analyzed": int(len(df)),
            "countries_with_poverty_data": int(len(pov_df)),
            "high_poverty_low_aid_count": int(len(hi_pov_low_aid)),
            "low_poverty_high_aid_count": int(len(lo_pov_hi_aid)),
            "mean_poverty_headcount_pct": round(float(pov_df["SI_POV_DDAY"].mean()), 2) if not pov_df.empty else None,
            "adequacy_breakdown": {str(k): int(v) for k, v in adequacy_counts.items()},
        },
        "correlations": corr_stats,
        "high_poverty_low_aid": [r for r in rows if r["country_code"] in set(hi_pov_low_aid["country_code"])][:25],
        "low_poverty_high_aid": [r for r in rows if r["country_code"] in set(lo_pov_hi_aid["country_code"])][:25],
        "items": rows,
        "provenance": build_provenance(store, scored, sc),
    }


def get_health_aid_payload(
    store: DataStore,
    scope: str = "multi_country_co_recipient",
    region: Optional[str] = None,
    income_level: Optional[str] = None,
) -> Dict[str, Any]:
    """Module 2: Healthcare Need vs. Aid Allocation Analysis across 6 World Bank Health Indicators."""
    sc = _validate_scope(scope)
    scored, _, _ = _get_scored_df(store)
    df = _scope_filter(scored, sc)
    if region and region.strip():
        df = df[df["region_name"].fillna("").str.lower() == region.strip().lower()]
    if income_level and income_level.strip():
        df = df[df["income_level_name"].fillna("").str.lower() == income_level.strip().lower()]

    sec_df = store.dev_tables.get("sector_need_mismatch", pd.DataFrame())
    health_sec = pd.DataFrame()
    if not sec_df.empty:
        health_sec = sec_df[sec_df["sector_domain"] == "Health & Reproductive Health"][
            ["country_code", "sector_budget_usd", "sector_disbursement_usd", "sector_aid_per_capita_usd", "sector_share_of_country_pct"]
        ].rename(columns={
            "sector_budget_usd": "health_budget_usd",
            "sector_disbursement_usd": "health_disbursement_usd",
            "sector_aid_per_capita_usd": "health_aid_per_capita_usd",
            "sector_share_of_country_pct": "health_share_of_aid_pct",
        })
        df = df.merge(health_sec, on="country_code", how="left")
    for col in ("health_budget_usd", "health_disbursement_usd", "health_aid_per_capita_usd", "health_share_of_aid_pct"):
        if col not in df.columns:
            df[col] = 0.0
    df["health_budget_usd"] = df["health_budget_usd"].fillna(0.0)
    df["health_disbursement_usd"] = df["health_disbursement_usd"].fillna(0.0)
    df["health_aid_per_capita_usd"] = df["health_aid_per_capita_usd"].fillna(0.0)

    health_specs = [s for s in WDI_INDICATORS if s.domain == "health"]
    health_corrs: List[Dict[str, Any]] = []
    valid_base = df[df["aid_per_capita_usd"].notna() & (df["weighted_disbursement_usd"] > 0)]
    for spec in health_specs:
        col = spec.col_alias
        sub = valid_base[valid_base[col].notna()]
        if len(sub) >= 6:
            sr_tot = stats.spearmanr(sub[col].to_numpy(dtype=float), sub["aid_per_capita_usd"].to_numpy(dtype=float))
            sr_hl = stats.spearmanr(sub[col].to_numpy(dtype=float), sub["health_aid_per_capita_usd"].to_numpy(dtype=float))
            health_corrs.append({
                "indicator_code": spec.indicator_code,
                "indicator_name": spec.indicator_name,
                "direction": spec.direction,
                "sample_n": int(len(sub)),
                "spearman_vs_total_aid_pc": round(float(sr_tot.statistic), 4),
                "p_value_total_aid": round(float(sr_tot.pvalue), 6),
                "spearman_vs_health_aid_pc": round(float(sr_hl.statistic), 4),
                "p_value_health_aid": round(float(sr_hl.pvalue), 6),
            })

    ranked = df.sort_values(["health_need_score", "SH_STA_MMRT"], ascending=False, na_position="last")
    rows = [
        {
            "country_code": r["country_code"],
            "country_name": r["country_name"] or r["country_code"],
            "region_name": r["region_name"],
            "income_level_name": r["income_level_name"],
            "health_need_score": clean_value(r["health_need_score"]),
            "health_exp_pct_gdp": clean_value(r.get("SH_XPD_CHEX_GD_ZS")),
            "infant_mortality_per_1k": clean_value(r.get("SP_DYN_IMRT_IN")),
            "under5_mortality_per_1k": clean_value(r.get("SH_DYN_MORT")),
            "life_expectancy_yrs": clean_value(r.get("SP_DYN_LE00_IN")),
            "maternal_mortality_per_100k": clean_value(r.get("SH_STA_MMRT")),
            "physicians_per_1k": clean_value(r.get("SH_MED_PHYS_ZS")),
            "health_disbursement_usd": clean_value(r["health_disbursement_usd"]),
            "health_aid_per_capita_usd": clean_value(r["health_aid_per_capita_usd"]),
            "health_share_of_aid_pct": clean_value(r["health_share_of_aid_pct"]),
            "total_aid_per_capita_usd": clean_value(r["aid_per_capita_usd"]),
            "need_index": clean_value(r["need_index"]),
            "dni_tier": r.get("dni_tier"),
            "alignment_quadrant": r.get("alignment_quadrant"),
            "investigation_flag": bool(pd.notna(r["health_need_score"]) and float(r["health_need_score"]) >= 60.0 and float(r["health_disbursement_usd"]) < 500_000.0),
        }
        for _, r in ranked.iterrows()
    ]
    flagged = [r for r in rows if r["investigation_flag"]]

    return {
        "scope": sc,
        "summary": {
            "countries_analyzed": int(len(df)),
            "high_health_need_count": int((df["health_need_score"].fillna(-1) >= 60.0).sum()),
            "countries_flagged_for_investigation": int(len(flagged)),
            "total_health_disbursement_usd": round(float(df["health_disbursement_usd"].sum()), 2),
            "mean_health_need_score": round(float(df["health_need_score"].mean()), 2) if df["health_need_score"].notna().any() else None,
        },
        "health_correlations": health_corrs,
        "flagged_countries": flagged[:25],
        "items": rows,
        "non_causal_note": "Correlations between national health burdens and DAC Health aid reflect statistical association only, never causal effectiveness or negligence.",
        "provenance": build_provenance(store, scored, sc),
    }


def get_recommendations_payload(
    store: DataStore,
    scope: str = "multi_country_co_recipient",
    weights_json: Optional[str] = None,
    min_indicators: int = 4,
) -> Dict[str, Any]:
    sc = _validate_scope(scope)
    scored, _, _ = _get_scored_df(store, weights_json, min_indicators)
    stats_res = get_statistical_analysis_payload(store, sc, weights_json, min_indicators)
    sec_res = get_sector_analysis_payload(store, sc)

    co = scored[scored["country_code"] != "IN"].copy()
    high_need_low_aid = co[co["mismatch_category"] == "HIGH_NEED_LOW_AID_IN_PORTFOLIO"].sort_values("mismatch_score", ascending=False)
    low_need_high_aid = co[co["mismatch_category"] == "LOW_NEED_HIGH_AID_IN_PORTFOLIO"].sort_values("mismatch_score", ascending=True)
    high_hhi = co[co["donor_hhi"].notna() & (co["donor_hhi"] >= 5000) & (co["weighted_disbursement_usd"] > 0)]
    insufficient = scored[scored["mismatch_category"] == "INSUFFICIENT_DATA"]

    spear = next((t for t in stats_res["correlation_tests"] if "Spearman rho: Need Index vs. Aid" in t["test_name"]), {})
    top_sec = sorted(sec_res["domain_summaries"], key=lambda x: x["total_disbursement_usd"], reverse=True)
    lowest_sec = sorted([d for d in top_sec if d["sector_domain"] != "Governance, Environment & Multi-Sector"], key=lambda x: x["total_disbursement_usd"])

    recommendations: List[Dict[str, Any]] = [
        {
            "id": "REC-01",
            "title": "Review High-Need Co-Recipients Receiving Minimal Portfolio Aid Per Capita",
            "priority": "High",
            "category": "Geographic Targeting",
            "identified_issue": (
                f"VERIFIED OBSERVATION: {len(high_need_low_aid)} WDI-scored co-recipient countries exhibit Development Need Index >= 50 "
                f"with Mismatch Scores >= +20 in this portfolio (led by "
                + ", ".join(f"{r['country_name']} (Need {r['need_index']}, ${r['aid_per_capita_usd']}/cap)" for _, r in high_need_low_aid.head(4).iterrows())
                + ")."
            ),
            "supporting_evidence": {
                "flagged_countries_count": int(len(high_need_low_aid)),
                "top_examples": [
                    {
                        "country_code": r["country_code"],
                        "country_name": r["country_name"],
                        "need_index": clean_value(r["need_index"]),
                        "aid_per_capita_usd": clean_value(r["aid_per_capita_usd"]),
                        "mismatch_score": clean_value(r["mismatch_score"]),
                    }
                    for _, r in high_need_low_aid.head(6).iterrows()
                ],
            },
            "relevant_indicators": ["SI.POV.DDAY", "SH.DYN.MORT", "EG.ELC.ACCS.ZS", "SH.H2O.BASW.ZS", "NY.GDP.PCAP.CD"],
            "contributing_factors": [
                "Countries in this extract only receive shares of multi-country/global programs anchored in India.",
                "Conflict-affected or fragile economies may have fewer active joint regional consortia.",
            ],
            "hypotheses_requiring_investigation": [
                "Bilateral donors may fund these countries separately outside India-linked IATI multi-country activities.",
            ],
            "uncertainty_and_limitations": (
                "High mismatch within an India-anchored extract never proves intentional neglect or underfunding in total global ODA."
            ),
            "suggested_action": (
                "Cross-check national IATI country extracts (e.g., CF, CD, NE, TD) against global ODA before shifting multi-country budgets, "
                "and prioritize co-recipient outreach where global coverage confirms gaps."
            ),
        },
        {
            "id": "REC-02",
            "title": "Address Statistical Weak Alignment Between Need Index and Per-Capita Aid",
            "priority": "High",
            "category": "Allocation Alignment",
            "identified_issue": (
                f"VERIFIED OBSERVATION: Across {spear.get('sample_n', 0)} active co-recipients, Spearman correlation between Development Need Index "
                f"and Aid per Capita is rho = {spear.get('statistic')} (p = {spear.get('p_value')}, 95% CI {spear.get('confidence_interval_95')})."
            ),
            "supporting_evidence": spear,
            "relevant_indicators": ["NY.GDP.PCAP.CD", "SP.POP.TOTL", "SI.POV.DDAY", "SH.DYN.MORT"],
            "contributing_factors": [
                f"{len(low_need_high_aid)} lower-need countries receive disproportionately high per-capita shares (often small-population or regional hub countries).",
                "IATI country_pct splits may assign equal percentages across heterogeneous partners regardless of population.",
            ],
            "hypotheses_requiring_investigation": [
                "Equal percentage splitting (1/N partners) inflates per-capita aid in smaller partner nations.",
            ],
            "uncertainty_and_limitations": "Correlation does not imply causation; small populations mechanically elevate per-capita ratios.",
            "suggested_action": (
                "Encourage IATI reporting organizations to weight multi-country partner shares by population/need metrics rather than uniform 1/N splits."
            ),
        },
        {
            "id": "REC-03",
            "title": "Rebalance Sectoral Exposure Toward Underserved Human-Capital Domains (Education & WASH)",
            "priority": "Medium",
            "category": "Sector Allocation",
            "identified_issue": (
                f"VERIFIED OBSERVATION: Highest FX-converted disbursements flow to {top_sec[0]['sector_domain']} "
                f"(${top_sec[0]['total_disbursement_usd']:,.2f}), whereas {lowest_sec[0]['sector_domain']} receives "
                f"${lowest_sec[0]['total_disbursement_usd']:,.2f} and {lowest_sec[1]['sector_domain']} receives ${lowest_sec[1]['total_disbursement_usd']:,.2f}."
            )
            if len(lowest_sec) >= 2 and top_sec
            else "VERIFIED OBSERVATION: Sectoral disbursements cluster heavily in infrastructure and multi-sector categories.",
            "supporting_evidence": sec_res["domain_summaries"],
            "relevant_indicators": ["SE.SEC.ENRR", "SE.PRM.ENRR", "SH.H2O.BASW.ZS", "EG.ELC.ACCS.ZS", "SH.DYN.MORT"],
            "contributing_factors": [
                "Large sovereign infrastructure loans (energy/transport) skew total USD volume relative to social/WASH grants.",
                "Some education/WASH components are tagged under non-DAC vocabularies or 'UNSPECIFIED'.",
            ],
            "hypotheses_requiring_investigation": [
                "Disaggregating multi-sector codes (vocabulary '5'/'99') could reveal embedded education or health components.",
            ],
            "uncertainty_and_limitations": "Sector weights follow primary OECD DAC codes; cross-cutting gender/education activities may be under-attributed.",
            "suggested_action": (
                "Require explicit OECD DAC 5-digit sector percentage breakdowns in incoming IATI feeds and audit Education/WASH coverage in high-need countries."
            ),
        },
        {
            "id": "REC-04",
            "title": "Mitigate Single-Donor Concentration Risk Across Co-Recipients",
            "priority": "Medium",
            "category": "Donor Diversification",
            "identified_issue": (
                f"VERIFIED OBSERVATION: {len(high_hhi)} of {len(co[co['weighted_disbursement_usd'] > 0])} funded co-recipient countries exhibit "
                f"Herfindahl-Hirschman Index (HHI) >= 5,000, indicating >70% reliance on a single reporting organization."
            ),
            "supporting_evidence": {
                "high_hhi_country_count": int(len(high_hhi)),
                "examples": [
                    {
                        "country_code": r["country_code"],
                        "country_name": r["country_name"],
                        "donor_hhi": clean_value(r["donor_hhi"]),
                        "donor_count": int(r["donor_count"]),
                        "top_donor_ref": r["top_donor_ref"],
                    }
                    for _, r in high_hhi.sort_values("donor_hhi", ascending=False).head(6).iterrows()
                ],
            },
            "relevant_indicators": ["NY.GDP.PCAP.CD", "SL.UEM.TOTL.ZS"],
            "contributing_factors": ["Most co-recipients participate in only 1–3 multi-country programs inside this extract."],
            "hypotheses_requiring_investigation": ["Single-donor reversals or project closures could halt 100% of tracked inflows for these countries."],
            "uncertainty_and_limitations": "HHI here measures donor concentration within India-anchored multi-country projects only.",
            "suggested_action": "Flag high-HHI + high-need co-recipients in coordination briefings for multi-donor co-financing.",
        },
        {
            "id": "REC-05",
            "title": "Improve WDI Territory & FX Coverage Without Interpolating Missing Metrics",
            "priority": "Medium",
            "category": "Data Quality & Governance",
            "identified_issue": (
                f"VERIFIED OBSERVATION: {len(insufficient)} IATI recipient codes ({', '.join(insufficient['country_code'].tolist())}) lack World Bank WDI sovereign coverage, "
                f"and extreme poverty (SI.POV.DDAY) covers {next((i['countries_with_data'] for i in store.wdi_metadata.get('indicators', []) if i['indicator_code'] == 'SI.POV.DDAY'), 'N/A')}/185 countries."
            ),
            "supporting_evidence": {
                "insufficient_data_codes": insufficient["country_code"].tolist(),
                "unconverted_fx_currencies": ["XDR (IMF SDR)", "Post-2025 future years"],
            },
            "relevant_indicators": ["SI.POV.DDAY", "SP.POP.TOTL"],
            "contributing_factors": ["Household poverty surveys occur every 3–5 years; small overseas territories are excluded from World Bank WDI sovereign series."],
            "hypotheses_requiring_investigation": ["UN Statistics Division or IMF SDR FX feeds would close remaining coverage gaps without fabrication."],
            "uncertainty_and_limitations": "AIDINTEL intentionally leaves missing values null rather than imputing synthetic socio-economic baselines.",
            "suggested_action": "Display explicit missing-indicator badges alongside Need Index scores and optionally ingest IMF SDR/UNSD data in future phases.",
        },
    ]

    return {
        "scope": sc,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations,
        "provenance": build_provenance(store, scored, sc),
    }
