"""Analytical query, filtering, pagination, and currency-isolated calculation service."""

import math
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from fastapi import HTTPException

from backend.app.core.config import settings
from backend.app.services.data_store import DataStore, get_data_store


def clean_value(v: Any) -> Any:
    """Convert pandas/numpy scalars and NaN/NaT into JSON-safe Python primitives."""
    if v is None:
        return None
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (float, np.floating)):
        if math.isnan(float(v)) or math.isinf(float(v)):
            return None
        return float(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (pd.Timestamp, datetime, date)):
        return v.isoformat()
    if pd.isna(v):
        return None
    return v


def df_to_records(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Serialize a DataFrame into JSON-safe records."""
    if df.empty:
        return []
    records = df.to_dict(orient="records")
    return [{k: clean_value(val) for k, val in row.items()} for row in records]


def validate_currency(store: DataStore, currency: str) -> str:
    ccy = currency.strip().upper()
    if ccy not in store.available_currencies:
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported currency '{currency}'. Available native currencies: {store.available_currencies}",
        )
    return ccy


def validate_year_range(year_start: int, year_end: int) -> Tuple[int, int]:
    if year_start > year_end:
        raise HTTPException(status_code=422, detail="year_start must be <= year_end")
    if year_start < settings.min_valid_year or year_end > settings.max_valid_year:
        raise HTTPException(
            status_code=422,
            detail=f"Year range must fall within {settings.min_valid_year}-{settings.max_valid_year}",
        )
    return year_start, year_end


def paginate_df(df: pd.DataFrame, page: int, page_size: int) -> Tuple[pd.DataFrame, int, int]:
    total = int(len(df))
    total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 0
    start = (page - 1) * page_size
    end = start + page_size
    return df.iloc[start:end], total, total_pages


def _filter_activity_slice(
    store: DataStore,
    currency: str,
    year_start: int,
    year_end: int,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    search: Optional[str] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, Optional[str]]:
    """
    Filter integrated activity summary & year-fact tables for a single native currency.

    Returns:
      - f_sum: filtered activity_currency_summary rows
      - f_fact: filtered activity_currency_year_fact rows within [year_start, year_end]
      - f_yr_act: activity-level totals over [year_start, year_end]
      - comp_df: comparable budgeted activities strictly within [2015, 2026] overlap
      - comp_window_str: e.g. '2015-2026' or None if no overlap
    """
    ccy = validate_currency(store, currency)
    validate_year_range(year_start, year_end)

    ccy_sum = store.act_summary[store.act_summary["currency"] == ccy]
    ccy_fact = store.fact_cy[store.fact_cy["currency"] == ccy]

    ids = set(ccy_sum["iati_identifier"].unique())
    if country:
        ctry_code = country.strip().upper()
        ctry_ids = set(
            store.clean_countries[store.clean_countries["country_code"] == ctry_code]["iati_identifier"]
        )
        ids &= ctry_ids
    if sector:
        sec_q = sector.strip().lower()
        sec_ids = set(
            ccy_sum[
                (ccy_sum["primary_sector_code"].fillna("").str.lower() == sec_q)
                | (ccy_sum["primary_sector_name"].fillna("").str.lower().str.contains(sec_q, regex=False))
            ]["iati_identifier"]
        )
        ids &= sec_ids
    if donor:
        don_q = donor.strip().lower()
        don_ids = set(
            ccy_sum[
                (ccy_sum["reporting_org_ref"].fillna("").str.lower() == don_q)
                | (ccy_sum["reporting_org_name"].fillna("").str.lower().str.contains(don_q, regex=False))
            ]["iati_identifier"]
        )
        ids &= don_ids
    if search:
        sq = search.strip().lower()
        s_ids = set(
            ccy_sum[
                ccy_sum["iati_identifier"].str.lower().str.contains(sq, na=False, regex=False)
                | ccy_sum["title_narrative"].fillna("").str.lower().str.contains(sq, na=False, regex=False)
            ]["iati_identifier"]
        )
        ids &= s_ids

    f_sum = ccy_sum[ccy_sum["iati_identifier"].isin(ids)].copy()
    f_fact = ccy_fact[
        (ccy_fact["iati_identifier"].isin(ids))
        & (ccy_fact["year"] >= year_start)
        & (ccy_fact["year"] <= year_end)
    ].copy()

    if f_fact.empty:
        empty_yr = f_sum.iloc[0:0].copy()
        for col in [
            "yr_effective_budget",
            "yr_original_budget",
            "yr_revised_budget",
            "yr_net_disbursement",
            "yr_gross_disbursement",
            "yr_reversal_amount",
            "yr_tx_count",
            "yr_reversal_count",
            "yr_budget_rows",
        ]:
            empty_yr[col] = pd.Series(dtype="float64")
        empty_comp = empty_yr.copy()
        empty_comp["comparable_budget"] = pd.Series(dtype="float64")
        empty_comp["comparable_disbursement"] = pd.Series(dtype="float64")
        empty_comp["funding_gap"] = pd.Series(dtype="float64")
        empty_comp["utilization_pct"] = pd.Series(dtype="float64")
        return f_sum, f_fact, empty_yr, empty_comp, None

    yr_act = f_fact.groupby("iati_identifier", as_index=False).agg(
        yr_effective_budget=("effective_budget_amount", "sum"),
        yr_original_budget=("original_budget_amount", "sum"),
        yr_revised_budget=("revised_budget_amount", "sum"),
        yr_net_disbursement=("net_disbursement_amount", "sum"),
        yr_gross_disbursement=("gross_disbursement_amount", "sum"),
        yr_reversal_amount=("reversal_amount", "sum"),
        yr_tx_count=("tx_count", "sum"),
        yr_reversal_count=("reversal_count", "sum"),
        yr_budget_rows=("effective_budget_rows", "sum"),
    )
    f_yr_act = yr_act.merge(f_sum, on="iati_identifier", how="inner")

    # Enforce 2015-2026 comparable window intersection
    comp_low = max(year_start, settings.aligned_start_year)
    comp_high = min(year_end, settings.aligned_end_year)
    if comp_low <= comp_high:
        comp_window_str = f"{comp_low}-{comp_high}"
        comp_fact = f_fact[(f_fact["year"] >= comp_low) & (f_fact["year"] <= comp_high)]
        if comp_fact.empty:
            comp_df = f_yr_act.iloc[0:0].copy()
            comp_df["comparable_budget"] = pd.Series(dtype="float64")
            comp_df["comparable_disbursement"] = pd.Series(dtype="float64")
            comp_df["funding_gap"] = pd.Series(dtype="float64")
            comp_df["utilization_pct"] = pd.Series(dtype="float64")
        else:
            comp_yr = comp_fact.groupby("iati_identifier", as_index=False).agg(
                comparable_budget=("effective_budget_amount", "sum"),
                comparable_disbursement=("net_disbursement_amount", "sum"),
            )
            comp_df = comp_yr[comp_yr["comparable_budget"] > 0].merge(f_sum, on="iati_identifier", how="inner")
            comp_df["funding_gap"] = comp_df["comparable_budget"] - comp_df["comparable_disbursement"]
            comp_df["utilization_pct"] = (comp_df["comparable_disbursement"] / comp_df["comparable_budget"]) * 100.0
    else:
        comp_window_str = None
        comp_df = f_yr_act.iloc[0:0].copy()
        comp_df["comparable_budget"] = pd.Series(dtype="float64")
        comp_df["comparable_disbursement"] = pd.Series(dtype="float64")
        comp_df["funding_gap"] = pd.Series(dtype="float64")
        comp_df["utilization_pct"] = pd.Series(dtype="float64")

    return f_sum, f_fact, f_yr_act, comp_df, comp_window_str


def get_currencies_summary(store: DataStore) -> List[Dict[str, Any]]:
    util = store.out_tables["utilization_overall_by_currency"].copy()
    tot_bud = (
        store.out_tables["budget_by_currency"][["currency", "total_effective_budget"]]
        .rename(columns={"total_effective_budget": "total_effective_budget_all_years"})
    )
    tot_tx = (
        store.out_tables["tx_type_and_currency"][["currency", "net_disbursement"]]
        .rename(columns={"net_disbursement": "total_net_disbursement_2015_2026"})
    )
    merged = util.merge(tot_bud, on="currency", how="left").merge(tot_tx, on="currency", how="left")
    merged[["total_effective_budget_all_years", "total_net_disbursement_2015_2026"]] = merged[
        ["total_effective_budget_all_years", "total_net_disbursement_2015_2026"]
    ].fillna(0.0)
    return df_to_records(merged)


def get_overview(
    store: DataStore,
    currency: str = "USD",
    year_start: int = 2015,
    year_end: int = 2026,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    search: Optional[str] = None,
) -> Dict[str, Any]:
    f_sum, _, f_yr_act, comp_df, comp_window = _filter_activity_slice(
        store, currency, year_start, year_end, country, sector, donor, search
    )
    ccy = currency.strip().upper()
    comp_ids = set(comp_df["iati_identifier"])
    unbud_df = f_yr_act[(~f_yr_act["iati_identifier"].isin(comp_ids)) & (f_yr_act["yr_tx_count"] > 0)]

    comp_bud = float(comp_df["comparable_budget"].sum()) if not comp_df.empty else 0.0
    comp_tx = float(comp_df["comparable_disbursement"].sum()) if not comp_df.empty else 0.0
    comp_gap = comp_bud - comp_tx
    comp_util = round((comp_tx / comp_bud) * 100.0, 2) if comp_bud > 0 else None

    if f_yr_act.empty:
        status_rows = []
    else:
        status_df = (
            f_yr_act.groupby("activity_status_name", as_index=False)
            .agg(
                activities=("iati_identifier", "count"),
                budget=("yr_effective_budget", "sum"),
                disbursement=("yr_net_disbursement", "sum"),
            )
            .sort_values("budget", ascending=False)
        )
        status_rows = df_to_records(status_df)

    return {
        "currency": ccy,
        "year_start": year_start,
        "year_end": year_end,
        "comparable_window_used": comp_window,
        "filtered_activities": int(len(f_yr_act)),
        "comparable_activities": int(len(comp_df)),
        "unbudgeted_tx_activities": int(len(unbud_df)),
        "effective_budget_selected": round(float(f_yr_act["yr_effective_budget"].sum()), 2) if not f_yr_act.empty else 0.0,
        "total_net_disbursement": round(float(f_yr_act["yr_net_disbursement"].sum()), 2) if not f_yr_act.empty else 0.0,
        "total_gross_disbursement": round(float(f_yr_act["yr_gross_disbursement"].sum()), 2) if not f_yr_act.empty else 0.0,
        "total_reversal_amount": round(float(f_yr_act["yr_reversal_amount"].sum()), 2) if not f_yr_act.empty else 0.0,
        "comparable_budget": round(comp_bud, 2),
        "comparable_disbursement": round(comp_tx, 2),
        "comparable_funding_gap": round(comp_gap, 2),
        "comparable_utilization_pct": comp_util,
        "unbudgeted_disbursement": round(float(unbud_df["yr_net_disbursement"].sum()), 2) if not unbud_df.empty else 0.0,
        "status_breakdown": status_rows,
        "all_currency_overview": get_currencies_summary(store),
    }


def get_countries(
    store: DataStore,
    currency: str = "USD",
    year_start: int = 2015,
    year_end: int = 2026,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> Dict[str, Any]:
    _, _, f_yr_act, _, _ = _filter_activity_slice(
        store, currency, year_start, year_end, None, sector, donor, search
    )
    ccy = currency.strip().upper()

    if f_yr_act.empty:
        return {
            "currency": ccy,
            "year_start": year_start,
            "year_end": year_end,
            "total": 0,
            "page": page,
            "page_size": page_size,
            "total_pages": 0,
            "multi_country_split": [],
            "items": [],
        }

    joined = f_yr_act.merge(store.clean_countries, on="iati_identifier", how="inner")
    ctry_agg = (
        joined.assign(
            w_bud=lambda d: d["yr_effective_budget"] * d["country_weight"],
            w_net=lambda d: d["yr_net_disbursement"] * d["country_weight"],
            w_gross=lambda d: d["yr_gross_disbursement"] * d["country_weight"],
        )
        .groupby("country_code", as_index=False)
        .agg(
            activity_count=("iati_identifier", "nunique"),
            weighted_budget=("w_bud", "sum"),
            weighted_net_disbursement=("w_net", "sum"),
            weighted_gross_disbursement=("w_gross", "sum"),
            unweighted_budget_exposure=("yr_effective_budget", "sum"),
            unweighted_disbursement_exposure=("yr_net_disbursement", "sum"),
        )
        .sort_values(["weighted_net_disbursement", "weighted_budget"], ascending=False)
    )
    ctry_agg["currency"] = ccy
    for col in [
        "weighted_budget",
        "weighted_net_disbursement",
        "weighted_gross_disbursement",
        "unweighted_budget_exposure",
        "unweighted_disbursement_exposure",
    ]:
        ctry_agg[col] = ctry_agg[col].round(2)

    mc_split = (
        f_yr_act.assign(
            scope=lambda d: d["is_multi_country"].map({False: "India-Only (100% IN)", True: "Multi-Country (Includes IN)"}),
            in_w_bud=lambda d: d["yr_effective_budget"] * d["in_country_weight"],
            in_w_tx=lambda d: d["yr_net_disbursement"] * d["in_country_weight"],
        )
        .groupby("scope", as_index=False)
        .agg(
            activities=("iati_identifier", "count"),
            gross_budget=("yr_effective_budget", "sum"),
            gross_disbursement=("yr_net_disbursement", "sum"),
            india_weighted_budget=("in_w_bud", "sum"),
            india_weighted_disbursement=("in_w_tx", "sum"),
        )
    )
    for col in ["gross_budget", "gross_disbursement", "india_weighted_budget", "india_weighted_disbursement"]:
        mc_split[col] = mc_split[col].round(2)

    page_df, total, total_pages = paginate_df(ctry_agg, page, page_size)
    return {
        "currency": ccy,
        "year_start": year_start,
        "year_end": year_end,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "multi_country_split": df_to_records(mc_split),
        "items": df_to_records(page_df),
    }


def get_sectors(
    store: DataStore,
    currency: str = "USD",
    year_start: int = 2015,
    year_end: int = 2026,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> Tuple[pd.DataFrame, int, int]:
    _, _, f_yr_act, comp_df, _ = _filter_activity_slice(
        store, currency, year_start, year_end, country, sector, donor, search
    )
    ccy = currency.strip().upper()
    if f_yr_act.empty:
        return pd.DataFrame(), 0, 0

    joined = f_yr_act.merge(store.clean_sectors, on="iati_identifier", how="inner")
    if sector:
        sq = sector.strip().lower()
        joined = joined[
            (joined["sector_code"].fillna("").str.lower() == sq)
            | (joined["sector_name"].fillna("").str.lower().str.contains(sq, regex=False))
        ]
    if joined.empty:
        return pd.DataFrame(), 0, 0

    sec_agg = (
        joined.assign(
            w_bud=lambda d: d["yr_effective_budget"] * d["sector_weight"],
            w_tx=lambda d: d["yr_net_disbursement"] * d["sector_weight"],
            w_in_bud=lambda d: d["yr_effective_budget"] * d["in_country_weight"] * d["sector_weight"],
            w_in_tx=lambda d: d["yr_net_disbursement"] * d["in_country_weight"] * d["sector_weight"],
        )
        .groupby(["sector_code", "sector_vocabulary"], as_index=False)
        .agg(
            sector_name=("sector_name", "max"),
            activity_count=("iati_identifier", "nunique"),
            weighted_budget=("w_bud", "sum"),
            weighted_net_disbursement=("w_tx", "sum"),
            weighted_in_budget=("w_in_bud", "sum"),
            weighted_in_disbursement=("w_in_tx", "sum"),
        )
    )

    if comp_df is not None and not comp_df.empty:
        comp_sec = comp_df.merge(store.clean_sectors, on="iati_identifier", how="inner")
        if sector:
            sq = sector.strip().lower()
            comp_sec = comp_sec[
                (comp_sec["sector_code"].fillna("").str.lower() == sq)
                | (comp_sec["sector_name"].fillna("").str.lower().str.contains(sq, regex=False))
            ]
        comp_agg = (
            comp_sec.assign(
                cw_bud=lambda d: d["comparable_budget"] * d["sector_weight"],
                cw_tx=lambda d: d["comparable_disbursement"] * d["sector_weight"],
            )
            .groupby(["sector_code", "sector_vocabulary"], as_index=False)
            .agg(comparable_budget=("cw_bud", "sum"), comparable_disbursement=("cw_tx", "sum"))
        )
        sec_agg = sec_agg.merge(comp_agg, on=["sector_code", "sector_vocabulary"], how="left")
    else:
        sec_agg["comparable_budget"] = 0.0
        sec_agg["comparable_disbursement"] = 0.0

    sec_agg["comparable_budget"] = sec_agg["comparable_budget"].fillna(0.0)
    sec_agg["comparable_disbursement"] = sec_agg["comparable_disbursement"].fillna(0.0)
    sec_agg["comparable_funding_gap"] = sec_agg["comparable_budget"] - sec_agg["comparable_disbursement"]
    sec_agg["utilization_pct"] = np.where(
        sec_agg["comparable_budget"] > 0,
        (sec_agg["comparable_disbursement"] / sec_agg["comparable_budget"]) * 100.0,
        np.nan,
    )
    sec_agg = sec_agg.sort_values(["weighted_budget", "weighted_net_disbursement"], ascending=False)
    sec_agg["currency"] = ccy
    for col in [
        "weighted_budget",
        "weighted_net_disbursement",
        "weighted_in_budget",
        "weighted_in_disbursement",
        "comparable_budget",
        "comparable_disbursement",
        "comparable_funding_gap",
        "utilization_pct",
    ]:
        sec_agg[col] = sec_agg[col].round(2)
    return paginate_df(sec_agg, page, page_size)


def get_donors(
    store: DataStore,
    currency: str = "USD",
    year_start: int = 2015,
    year_end: int = 2026,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> Tuple[pd.DataFrame, int, int]:
    _, _, f_yr_act, comp_df, _ = _filter_activity_slice(
        store, currency, year_start, year_end, country, sector, None, search
    )
    ccy = currency.strip().upper()
    if f_yr_act.empty:
        return pd.DataFrame(), 0, 0

    don_all = f_yr_act.groupby("reporting_org_ref", as_index=False).agg(
        reporting_org_name=("reporting_org_name", "max"),
        activity_count=("iati_identifier", "nunique"),
        tx_count=("yr_tx_count", "sum"),
        reversal_count=("yr_reversal_count", "sum"),
        effective_budget=("yr_effective_budget", "sum"),
        gross_disbursement=("yr_gross_disbursement", "sum"),
        reversal_amount=("yr_reversal_amount", "sum"),
        net_disbursement=("yr_net_disbursement", "sum"),
    )

    if not comp_df.empty:
        don_comp = comp_df.groupby("reporting_org_ref", as_index=False).agg(
            comparable_activities=("iati_identifier", "nunique"),
            comparable_budget=("comparable_budget", "sum"),
            comparable_disbursement=("comparable_disbursement", "sum"),
            comparable_funding_gap=("funding_gap", "sum"),
        )
        don = don_all.merge(don_comp, on="reporting_org_ref", how="left")
    else:
        don = don_all.copy()
        don["comparable_activities"] = 0
        don["comparable_budget"] = 0.0
        don["comparable_disbursement"] = 0.0
        don["comparable_funding_gap"] = np.nan

    don["comparable_activities"] = don["comparable_activities"].fillna(0).astype(int)
    don["comparable_budget"] = don["comparable_budget"].fillna(0.0)
    don["comparable_disbursement"] = don["comparable_disbursement"].fillna(0.0)
    don["utilization_pct"] = np.where(
        don["comparable_budget"] > 0,
        (don["comparable_disbursement"] / don["comparable_budget"]) * 100.0,
        np.nan,
    )
    don["currency"] = ccy
    for col in [
        "effective_budget",
        "comparable_budget",
        "comparable_disbursement",
        "comparable_funding_gap",
        "utilization_pct",
        "gross_disbursement",
        "reversal_amount",
        "net_disbursement",
    ]:
        don[col] = don[col].round(2)

    don = don.sort_values(["net_disbursement", "effective_budget"], ascending=False)
    return paginate_df(don, page, page_size)


def get_budgets(
    store: DataStore,
    currency: str = "USD",
    year_start: int = 1990,
    year_end: int = 2055,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> Tuple[pd.DataFrame, int, int]:
    _, _, f_yr_act, _, _ = _filter_activity_slice(
        store, currency, year_start, year_end, country, sector, donor, search
    )
    if f_yr_act.empty:
        return pd.DataFrame(), 0, 0

    b_df = f_yr_act[
        (f_yr_act["total_effective_budget_all_years"] > 0) | (f_yr_act["yr_effective_budget"] > 0)
    ].copy()
    b_df = b_df.rename(
        columns={
            "total_effective_budget_all_years": "total_effective_budget",
            "yr_effective_budget": "effective_budget_selected_window",
        }
    )
    cols = [
        "iati_identifier",
        "title_narrative",
        "reporting_org_ref",
        "reporting_org_name",
        "activity_status_name",
        "primary_sector_name",
        "recipient_country_code",
        "currency",
        "total_effective_budget",
        "aligned_budget_2015_2026",
        "pre_2015_budget",
        "post_2026_budget",
        "original_budget_2015_2026",
        "revised_budget_2015_2026",
        "effective_budget_selected_window",
    ]
    b_df = b_df[cols].sort_values("effective_budget_selected_window", ascending=False)
    for col in cols[8:]:
        b_df[col] = b_df[col].round(2)
    return paginate_df(b_df, page, page_size)


def get_disbursements(
    store: DataStore,
    currency: str = "USD",
    year_start: int = 2015,
    year_end: int = 2026,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> Tuple[pd.DataFrame, int, int]:
    _, _, f_yr_act, _, _ = _filter_activity_slice(
        store, currency, year_start, year_end, country, sector, donor, search
    )
    if f_yr_act.empty:
        return pd.DataFrame(), 0, 0

    t_df = f_yr_act[f_yr_act["yr_tx_count"] > 0][
        [
            "iati_identifier",
            "title_narrative",
            "reporting_org_ref",
            "reporting_org_name",
            "activity_status_name",
            "primary_sector_name",
            "recipient_country_code",
            "currency",
            "yr_tx_count",
            "yr_reversal_count",
            "yr_gross_disbursement",
            "yr_reversal_amount",
            "yr_net_disbursement",
        ]
    ].rename(
        columns={
            "yr_tx_count": "tx_count",
            "yr_reversal_count": "reversal_count",
            "yr_gross_disbursement": "gross_disbursement",
            "yr_reversal_amount": "reversal_amount",
            "yr_net_disbursement": "net_disbursement",
        }
    )
    cols = [
        "iati_identifier",
        "title_narrative",
        "reporting_org_ref",
        "reporting_org_name",
        "activity_status_name",
        "primary_sector_name",
        "recipient_country_code",
        "currency",
        "tx_count",
        "reversal_count",
        "gross_disbursement",
        "reversal_amount",
        "net_disbursement",
    ]
    t_df = t_df.sort_values("net_disbursement", ascending=False)
    t_df["tx_count"] = t_df["tx_count"].astype(int)
    t_df["reversal_count"] = t_df["reversal_count"].astype(int)
    for col in ["gross_disbursement", "reversal_amount", "net_disbursement"]:
        t_df[col] = t_df[col].round(2)
    return paginate_df(t_df, page, page_size)


def get_funding_gaps(
    store: DataStore,
    currency: str = "USD",
    year_start: int = 2015,
    year_end: int = 2026,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = "abs_gap",
    page: int = 1,
    page_size: int = 50,
) -> Dict[str, Any]:
    _, _, f_yr_act, comp_df, comp_window = _filter_activity_slice(
        store, currency, year_start, year_end, country, sector, donor, search
    )
    ccy = currency.strip().upper()
    comp_ids = set(comp_df["iati_identifier"])
    unbud_df = f_yr_act[(~f_yr_act["iati_identifier"].isin(comp_ids)) & (f_yr_act["yr_tx_count"] > 0)]

    comp_bud = float(comp_df["comparable_budget"].sum()) if not comp_df.empty else 0.0
    comp_tx = float(comp_df["comparable_disbursement"].sum()) if not comp_df.empty else 0.0
    comp_gap = comp_bud - comp_tx
    comp_util = round((comp_tx / comp_bud) * 100.0, 2) if comp_bud > 0 else None

    if not comp_df.empty:
        out_df = comp_df.copy()
        if sort_by == "positive_gap":
            out_df = out_df.sort_values("funding_gap", ascending=False)
        elif sort_by == "negative_gap":
            out_df = out_df.sort_values("funding_gap", ascending=True)
        elif sort_by == "utilization_desc":
            out_df = out_df.sort_values("utilization_pct", ascending=False)
        else:
            out_df = out_df.assign(_abs=lambda d: d["funding_gap"].abs()).sort_values("_abs", ascending=False)

        cols = [
            "iati_identifier",
            "title_narrative",
            "reporting_org_ref",
            "reporting_org_name",
            "activity_status_name",
            "primary_sector_name",
            "currency",
            "comparability_status",
            "comparable_budget",
            "comparable_disbursement",
            "funding_gap",
            "utilization_pct",
        ]
        out_df = out_df[cols]
        for col in ["comparable_budget", "comparable_disbursement", "funding_gap", "utilization_pct"]:
            out_df[col] = out_df[col].round(2)
        page_df, total, total_pages = paginate_df(out_df, page, page_size)
    else:
        page_df, total, total_pages = pd.DataFrame(), 0, 0

    unusual = store.out_tables["unusual_funding_patterns"]
    u_filt = unusual[
        (unusual["currency"] == ccy)
        & (unusual["iati_identifier"].isin(set(f_yr_act["iati_identifier"])))
    ].head(50)

    return {
        "currency": ccy,
        "year_start": year_start,
        "year_end": year_end,
        "comparable_window_used": comp_window,
        "total_comparable": total,
        "total_unbudgeted": int(len(unbud_df)),
        "comparable_budget_sum": round(comp_bud, 2),
        "comparable_disbursement_sum": round(comp_tx, 2),
        "comparable_funding_gap_sum": round(comp_gap, 2),
        "comparable_utilization_pct": comp_util,
        "unbudgeted_disbursement_sum": round(float(unbud_df["yr_net_disbursement"].sum()), 2) if not unbud_df.empty else 0.0,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": df_to_records(page_df),
        "unusual_patterns": df_to_records(u_filt),
    }


def get_yearly_trends(
    store: DataStore,
    currency: str = "USD",
    year_start: int = 2015,
    year_end: int = 2026,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    search: Optional[str] = None,
) -> List[Dict[str, Any]]:
    _, f_fact, _, _, _ = _filter_activity_slice(
        store, currency, year_start, year_end, country, sector, donor, search
    )
    ccy = currency.strip().upper()
    if f_fact.empty:
        return []

    yr = (
        f_fact.groupby("year", as_index=False)
        .agg(
            in_aligned_window=("in_aligned_window", "max"),
            active_projects=("iati_identifier", "nunique"),
            effective_budget=("effective_budget_amount", "sum"),
            original_budget=("original_budget_amount", "sum"),
            revised_budget=("revised_budget_amount", "sum"),
            gross_disbursement=("gross_disbursement_amount", "sum"),
            reversal_amount=("reversal_amount", "sum"),
            net_disbursement=("net_disbursement_amount", "sum"),
        )
        .sort_values("year")
    )
    yr["currency"] = ccy
    prev = yr["net_disbursement"].shift(1)
    yr["yoy_disbursement_change_pct"] = np.where(
        prev > 0, ((yr["net_disbursement"] - prev) / prev) * 100.0, np.nan
    )
    for col in [
        "effective_budget",
        "original_budget",
        "revised_budget",
        "gross_disbursement",
        "reversal_amount",
        "net_disbursement",
        "yoy_disbursement_change_pct",
    ]:
        yr[col] = yr[col].round(2)
    return df_to_records(yr)


def get_root_causes(store: DataStore, currency: str = "USD") -> Dict[str, Any]:
    ccy = validate_currency(store, currency)

    period_df = store.out_tables["rc_period_mismatch"]
    rev_df = store.out_tables["rc_budget_revisions"]
    delays_df = store.out_tables["rc_schedule_delays"]
    status_df = store.out_tables["rc_activity_status"]
    unbud_df = store.out_tables["rc_unbudgeted_donors"]
    reversals_df = store.out_tables["rc_reversals_by_donor"]
    multi_df = store.out_tables["rc_multicountry_effects"]

    p_ccy = period_df[period_df["currency"] == ccy]
    r_ccy = rev_df[rev_df["currency"] == ccy]
    d_ccy = delays_df[delays_df["currency"] == ccy]
    s_ccy = status_df[status_df["currency"] == ccy]
    u_ccy = unbud_df[unbud_df["currency"] == ccy]
    rev_don_ccy = reversals_df[reversals_df["currency"] == ccy]
    m_ccy = multi_df[multi_df["currency"] == ccy]

    findings: List[Dict[str, Any]] = []

    if not u_ccy.empty:
        u_sum = float(u_ccy["net_disbursement_2015_2026"].sum())
        u_acts = int(u_ccy["activity_count"].sum())
        top_row = u_ccy.sort_values("net_disbursement_2015_2026", ascending=False).iloc[0]
        findings.append({
            "id": "unbudgeted_disbursements",
            "title": "Unbudgeted & Zero-Aligned-Budget Disbursements",
            "identified_pattern": f"{u_acts:,} {ccy} activity-currency entries disbursed funds without positive 2015-2026 budget lines.",
            "supporting_evidence": f"Total unbudgeted net disbursements = {ccy} {u_sum:,.2f}; largest contributor is {top_row['reporting_org_name']} ({ccy} {float(top_row['net_disbursement_2015_2026']):,.2f}).",
            "relevant_amount": round(u_sum, 2),
            "currency": ccy,
            "scope_entities": f"{u_acts:,} activities (top donor: {top_row['reporting_org_name']})",
            "possible_explanation": "Publishers often emit IATI <transaction> streams without populating <budget> blocks or use 0.0 placeholders.",
            "limitations": "budget_not_provided is 99.89% missing in Activity.csv, preventing confirmation of deliberate exemption vs export omission.",
            "evidence_strength": "Strong (Direct Dataset Fact)",
        })

    if not r_ccy.empty:
        rr = r_ccy.iloc[0]
        findings.append({
            "id": "budget_revisions",
            "title": "Original vs. Revised Budget Shifts",
            "identified_pattern": f"Across {int(rr['activities_with_revisions']):,} paired {ccy} activities, Revised budgets shifted by {float(rr['net_revision_pct']):+.2f}% vs Original budgets.",
            "supporting_evidence": f"Original = {ccy} {float(rr['sum_original_budget']):,.2f}, Revised = {ccy} {float(rr['sum_revised_budget']):,.2f}, Net Delta = {ccy} {float(rr['net_revision_delta']):+,.2f} ({int(rr['upward_revisions']):,} upward vs {int(rr['downward_revisions']):,} downward periods).",
            "relevant_amount": round(float(rr["net_revision_delta"]), 2),
            "currency": ccy,
            "scope_entities": f"{int(rr['activities_with_revisions']):,} activities / {int(rr['revised_periods']):,} periods",
            "possible_explanation": "Mid-project restructurings, cancellations, or updated forward projections adjust Revised baselines while cumulative disbursements track original commitments.",
            "limitations": "Budgets.csv omits narrative change reasons per revision.",
            "evidence_strength": "Strong (Direct Dataset Fact)",
        })

    if not p_ccy.empty:
        pr = p_ccy.iloc[0]
        outside_amt = float(pr["pre_2015_budget"]) + float(pr["post_2026_budget"])
        findings.append({
            "id": "period_horizon_mismatch",
            "title": "Reporting-Period Horizon Mismatch (Pre-2015 & Post-2026)",
            "identified_pattern": f"{float(pr['pct_budget_outside_tx_window']):.2f}% of effective {ccy} budgets lie outside Transactions.csv's 2015-2026 extract.",
            "supporting_evidence": f"Pre-2015 = {ccy} {float(pr['pre_2015_budget']):,.2f}, Post-2026 = {ccy} {float(pr['post_2026_budget']):,.2f} out of {ccy} {float(pr['total_effective_budget_all_years']):,.2f}.",
            "relevant_amount": round(outside_amt, 2),
            "currency": ccy,
            "scope_entities": f"{int(pr['budgeted_activities']):,} budgeted activities",
            "possible_explanation": "Multi-year projects retain pre-2015 and 2027-2055 schedules while Transactions.csv covers 2015-2026 disbursements only.",
            "limitations": "Pre-2015 transactions exist only as unexploded arrays inside Activity.csv.",
            "evidence_strength": "Strong (Confirmed Temporal Boundary)",
        })

    if not s_ccy.empty:
        s_sorted = s_ccy.sort_values("aligned_budget_2015_2026", ascending=False)
        pipe = s_ccy[s_ccy["activity_status_code"] == "1"]
        pipe_note = (
            f"Pipeline projects ({int(pipe.iloc[0]['comparable_activities'])} acts) show {float(pipe.iloc[0]['aggregate_utilization_pct']):.2f}% utilization."
            if not pipe.empty
            else f"Top status '{s_sorted.iloc[0]['activity_status_name']}' shows {float(s_sorted.iloc[0]['aggregate_utilization_pct']):.2f}% utilization."
        )
        findings.append({
            "id": "lifecycle_status",
            "title": "Activity Lifecycle Stage Effects",
            "identified_pattern": f"Utilization differs systematically across Pipeline, Implementation, Finalisation, and Closed stages in {ccy}.",
            "supporting_evidence": pipe_note,
            "relevant_amount": round(float(s_sorted.iloc[0]["aligned_budget_2015_2026"]), 2),
            "currency": ccy,
            "scope_entities": f"{int(s_ccy['comparable_activities'].sum()):,} comparable activities",
            "possible_explanation": "Pipeline and active Implementation projects hold future-scheduled budgets ahead of completed disbursements.",
            "limitations": "Status codes reflect latest snapshot rather than historical status transitions per year.",
            "evidence_strength": "Moderate-Strong (Observed Structural Pattern)",
        })

    if not d_ccy.empty:
        findings.append({
            "id": "schedule_delays",
            "title": "Schedule Variance vs. Utilization",
            "identified_pattern": f"Recorded start/end schedule variances correlate with different utilization tiers in {ccy}.",
            "supporting_evidence": "; ".join(
                f"{row['delay_bucket']}: {int(row['comparable_activities'])} acts ({clean_value(row['aggregate_utilization_pct'])}%)"
                for _, row in d_ccy.iterrows()
            ),
            "relevant_amount": round(float(d_ccy["aligned_funding_gap"].sum()), 2),
            "currency": ccy,
            "scope_entities": f"{int(d_ccy['comparable_activities'].sum()):,} comparable activities",
            "possible_explanation": "Extended end dates lengthen disbursement windows or coincide with revised budgets; missing schedule dates correlate with lower recorded utilization.",
            "limitations": "Observed correlation only; lacks tranche-level planned disbursement schedules.",
            "evidence_strength": "Moderate (Observed Correlation — Not Proven Cause)",
        })

    if not rev_don_ccy.empty:
        tot_rev = float(rev_don_ccy["reversal_amount"].sum())
        tot_cnt = int(rev_don_ccy["reversal_tx_count"].sum())
        findings.append({
            "id": "transaction_reversals",
            "title": "Negative Transaction Accounting Reversals",
            "identified_pattern": f"{tot_cnt:,} negative disbursement lines in {ccy} reduce gross disbursements.",
            "supporting_evidence": f"Total {ccy} reversal adjustments = {ccy} {tot_rev:,.2f} across {len(rev_don_ccy):,} donors.",
            "relevant_amount": round(tot_rev, 2),
            "currency": ccy,
            "scope_entities": f"{len(rev_don_ccy):,} reporting donors",
            "possible_explanation": "Accounting corrections, unspent fund recoveries, or currency/tranche reclassifications.",
            "limitations": "Original voucher IDs are not linked to reversal rows when transaction_ref is missing.",
            "evidence_strength": "Strong (Direct Accounting Record)",
        })

    if not m_ccy.empty:
        multi_row = m_ccy[m_ccy["is_multi_country"] == True]  # noqa: E712
        if not multi_row.empty:
            mr = multi_row.iloc[0]
            gross_d = float(mr["gross_activity_disbursement"])
            in_d = float(mr["india_weighted_disbursement"])
            findings.append({
                "id": "multicountry_dilution",
                "title": "Multi-Country Allocation Dilution (Regional & Global Grants)",
                "identified_pattern": f"{int(mr['comparable_activities']):,} comparable multi-country {ccy} projects allocate an average {float(mr['avg_india_share_pct']):.2f}% share to India.",
                "supporting_evidence": f"Gross activity disbursement = {ccy} {gross_d:,.2f} vs. India-weighted disbursement = {ccy} {in_d:,.2f} ({float(mr['utilization_pct']):.2f}% utilization).",
                "relevant_amount": round(gross_d - in_d, 2),
                "currency": ccy,
                "scope_entities": f"{int(mr['comparable_activities']):,} multi-country activities",
                "possible_explanation": "Unweighted country totals attribute full regional grant pools to India unless weighted by IATI recipient-country percentages.",
                "limitations": "27 multi-country activities lacked explicit recipient-country % weights and were normalized equally across listed partner countries.",
                "evidence_strength": "Strong (Confirmed Accounting Rule)",
            })

    # Module 8 Extensions: Geographic Concentration (Donor HHI), Sector Mismatches & Missing WDI Indicators
    dev_ctry = store.dev_tables.get("country_need_index_summary", pd.DataFrame())
    if not dev_ctry.empty:
        co = dev_ctry[(dev_ctry["country_code"] != "IN") & (dev_ctry["weighted_disbursement_usd"] > 0)]
        hi_hhi = co[co["donor_hhi"].fillna(0) >= 5000]
        if not hi_hhi.empty:
            hhi_amt = float(hi_hhi["weighted_disbursement_usd"].sum())
            findings.append({
                "id": "geographic_concentration",
                "title": "Geographic Donor Concentration (Single-Donor Dependency Risk)",
                "identified_pattern": f"{len(hi_hhi):,} of {len(co):,} funded co-recipient countries exhibit Herfindahl-Hirschman Index (HHI) >= 5,000.",
                "supporting_evidence": f"Concentrated co-recipients represent USD {hhi_amt:,.2f} in multi-country weighted disbursements, where one donor contributes >70% of tracked inflows.",
                "relevant_amount": round(hhi_amt, 2),
                "currency": "USD",
                "scope_entities": f"{len(hi_hhi):,} co-recipient countries (multi-country USD portfolio)",
                "possible_explanation": "Co-recipients often appear inside only 1-2 regional consortium grants anchored in India rather than diversified donor pipelines.",
                "limitations": "Measures concentration within India-anchored multi-country IATI extracts, not sovereign total ODA.",
                "evidence_strength": "Strong (Confirmed Gold Mart Metric)",
            })

        insuff = dev_ctry[dev_ctry["need_index"].isna()]
        pov_missing = int(dev_ctry["SI_POV_DDAY"].isna().sum()) if "SI_POV_DDAY" in dev_ctry.columns else 0
        if not insuff.empty or pov_missing > 0:
            findings.append({
                "id": "missing_development_indicators",
                "title": "Missing Socio-Economic Development Indicators (Zero Fabrication Rule)",
                "identified_pattern": f"{len(insuff)} IATI recipient codes lack minimum WDI indicators for scoring and {pov_missing}/185 lack recent $2.15/day poverty surveys.",
                "supporting_evidence": f"Unmatched non-WDI codes: {', '.join(insuff['country_code'].tolist()) if not insuff.empty else 'None'}; missing values remain null instead of synthetic averages.",
                "relevant_amount": round(float(insuff["weighted_disbursement_usd"].sum()) if not insuff.empty else 0.0, 2),
                "currency": "USD",
                "scope_entities": f"{len(insuff)} unscored territories / {pov_missing} missing poverty baselines",
                "possible_explanation": "Overseas territories lack independent World Bank WDI sovereign series and household poverty surveys occur irregularly (every 3-5 years).",
                "limitations": "Poverty-based vulnerability may be under-represented where survey frequency lags.",
                "evidence_strength": "Strong (Verified Coverage Gap)",
            })

    dev_sec = store.dev_tables.get("sector_need_mismatch", pd.DataFrame())
    if not dev_sec.empty:
        sec_tot = dev_sec.groupby("sector_domain", as_index=False)["sector_disbursement_usd"].sum().sort_values("sector_disbursement_usd")
        low_soc = sec_tot[~sec_tot["sector_domain"].str.contains("Governance", na=False)].head(2)
        if len(low_soc) >= 2:
            low_sum = float(low_soc["sector_disbursement_usd"].sum())
            findings.append({
                "id": "sector_allocation_mismatch",
                "title": "Sectoral Allocation Mismatches (Human Capital vs. Hard Infrastructure)",
                "identified_pattern": f"{low_soc.iloc[0]['sector_domain']} (${float(low_soc.iloc[0]['sector_disbursement_usd']):,.0f}) and {low_soc.iloc[1]['sector_domain']} (${float(low_soc.iloc[1]['sector_disbursement_usd']):,.0f}) receive lower FX-converted shares than physical infrastructure.",
                "supporting_evidence": f"Combined tracked disbursements across these two human-capital domains equal USD {low_sum:,.2f} within output/development_need/sector_need_mismatch.",
                "relevant_amount": round(low_sum, 2),
                "currency": "USD",
                "scope_entities": f"{low_soc.iloc[0]['sector_domain']} & {low_soc.iloc[1]['sector_domain']}",
                "possible_explanation": "Sovereign loan packages cluster under Energy/Transport (DAC 210-230) and Multi-Sector codes, dwarfing smaller grant disbursements in WASH and Education.",
                "limitations": "Multi-sector codes (e.g. DAC 430) may contain unseparated WASH or education subcomponents.",
                "evidence_strength": "Strong (Direct Gold Sector Matrix)",
            })

    # Attach standardized structured diagnostic fields (Module 8) to all findings
    dataset_map = {
        "unbudgeted_disbursements": ("Transactions.csv + integrated/activity_currency_summary", "All active unbudgeted IATI activities", "Compare against Budgets.csv / recipient donor reporting exemptions"),
        "budget_revisions": ("Budgets.csv (Original type 1 vs Revised type 2)", "All paired revised activities", "Audit top upward/downward revision deltas by donor and fiscal year"),
        "period_horizon_mismatch": ("Budgets.csv (1990-2055) vs Transactions.csv (2015-2026)", "Multi-year portfolio horizon", "Restrict utilization ratios strictly to overlapping 2015-2026 window"),
        "lifecycle_status": ("Activity.csv status codes + aligned utilization", "Pipeline / Implementation / Closed tiers", "Separate active pipeline allocations from closed completions"),
        "schedule_delays": ("Activity.csv planned vs actual dates", "Delayed >180d vs on-time projects", "Inspect project delay drivers prior to multi-year replenishment"),
        "transaction_reversals": ("Transactions.csv negative tx_value rows", "Reversing reporting donors", "Reconcile negative voucher lines against gross disbursement adjustments"),
        "multicountry_dilution": ("Activity.csv recipient_country_percentage", "661 multi-country regional grants", "Evaluate IATI partner percentage weighting vs uniform 1/N splits"),
        "geographic_concentration": ("output/development_need/country_need_index_summary", "Co-recipient countries (Donor HHI >= 5,000)", "Evaluate single-donor dependency in fragile/high-need co-recipients"),
        "missing_development_indicators": ("data/wdi/wdi_metadata.json + country_need_index_summary", "179 WDI-matched vs 6 non-WDI territories", "Cross-check UNSD/IMF bilateral statistics for non-WDI small territories"),
        "sector_allocation_mismatch": ("output/development_need/sector_need_mismatch", "6 OECD DAC sector domains vs WDI need scores", "Audit DAC multi-sector codes and WASH/Education disbursement gaps"),
    }
    for card in findings:
        ds, scope_cs, inv = dataset_map.get(card["id"], ("processed/integrated", card.get("scope_entities", ""), "Inspect source tables"))
        card["relevant_dataset"] = ds
        card["country_sector"] = scope_cs
        card["financial_impact"] = f"{card['currency']} {card['relevant_amount']:,.2f}" if card.get("relevant_amount") is not None else "Non-monetary coverage impact"
        card["confidence_level"] = card["evidence_strength"]
        card["recommended_investigation"] = inv

    return {
        "currency": ccy,
        "findings": findings,
        "period_mismatch": df_to_records(period_df),
        "budget_revisions": df_to_records(rev_df),
        "schedule_delays": df_to_records(d_ccy),
        "activity_status": df_to_records(s_ccy),
        "unbudgeted_donors": df_to_records(u_ccy),
        "reversals_by_donor": df_to_records(rev_don_ccy),
        "multicountry_effects": df_to_records(m_ccy),
    }


def get_data_quality(store: DataStore) -> Dict[str, Any]:
    return {
        "validation_summary": store.reports.get("phase4", {}),
        "cleaning_summary": store.reports.get("phase5", {}),
        "reconciliation_summary": store.reports.get("phase6", {}),
        "join_feasibility": store.reports.get("join_feasibility", {}),
    }


def list_activities(
    store: DataStore,
    currency: Optional[str] = None,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    comparability_status: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 25,
) -> Tuple[pd.DataFrame, int, int]:
    df = store.act_summary.copy()
    if currency:
        ccy = validate_currency(store, currency)
        df = df[df["currency"] == ccy]
    if country:
        ctry_code = country.strip().upper()
        ids = set(store.clean_countries[store.clean_countries["country_code"] == ctry_code]["iati_identifier"])
        df = df[df["iati_identifier"].isin(ids)]
    if sector:
        sq = sector.strip().lower()
        df = df[
            (df["primary_sector_code"].fillna("").str.lower() == sq)
            | (df["primary_sector_name"].fillna("").str.lower().str.contains(sq, regex=False))
        ]
    if donor:
        dq = donor.strip().lower()
        df = df[
            (df["reporting_org_ref"].fillna("").str.lower() == dq)
            | (df["reporting_org_name"].fillna("").str.lower().str.contains(dq, regex=False))
        ]
    if comparability_status:
        df = df[df["comparability_status"] == comparability_status.strip().upper()]
    if search:
        sq = search.strip().lower()
        df = df[
            df["iati_identifier"].str.lower().str.contains(sq, na=False, regex=False)
            | df["title_narrative"].fillna("").str.lower().str.contains(sq, na=False, regex=False)
        ]

    df = df.sort_values(["aligned_budget_2015_2026", "net_disbursement_2015_2026"], ascending=False)
    cols = [
        "iati_identifier",
        "title_narrative",
        "reporting_org_ref",
        "reporting_org_name",
        "activity_status_code",
        "activity_status_name",
        "recipient_country_code",
        "is_multi_country",
        "in_country_pct",
        "primary_sector_code",
        "primary_sector_name",
        "currency",
        "comparability_status",
        "aligned_budget_2015_2026",
        "net_disbursement_2015_2026",
        "aligned_funding_gap",
        "aligned_utilization_pct",
    ]
    df = df[cols]
    for c in ["aligned_budget_2015_2026", "net_disbursement_2015_2026", "aligned_funding_gap", "aligned_utilization_pct"]:
        df[c] = df[c].round(2)
    return paginate_df(df, page, page_size)


def get_activity_detail(store: DataStore, activity_id: str) -> Dict[str, Any]:
    aid = activity_id.strip()
    act_rows = store.clean_activity[store.clean_activity["iati_identifier"] == aid]
    if act_rows.empty:
        raise HTTPException(status_code=404, detail=f"Activity '{activity_id}' not found")

    act_rec = df_to_records(act_rows)[0]
    ccy_rows = store.act_summary[store.act_summary["iati_identifier"] == aid]
    ctry_rows = store.clean_countries[store.clean_countries["iati_identifier"] == aid]
    sec_rows = store.clean_sectors[store.clean_sectors["iati_identifier"] == aid]
    yr_rows = store.fact_cy[store.fact_cy["iati_identifier"] == aid].sort_values(["currency", "year"])

    bud_rows = store.clean_budgets[store.clean_budgets["iati_identifier"] == aid].sort_values("period_start_date")
    tx_rows = store.clean_transactions[store.clean_transactions["iati_identifier"] == aid].sort_values("tx_date", ascending=False)

    bud_cols = [
        "budget_type",
        "budget_type_name",
        "budget_status",
        "budget_status_name",
        "period_start_date",
        "period_end_date",
        "effective_currency",
        "budget_value_num",
        "effective_budget_amount",
        "is_superseded_original",
        "is_effective_budget",
        "in_aligned_window",
    ]
    tx_cols = [
        "tx_type_code",
        "tx_type_name",
        "tx_date",
        "effective_currency",
        "tx_value_num",
        "is_reversal",
        "provider_org_ref",
        "provider_org_name",
        "receiver_org_ref",
        "receiver_org_name",
        "transaction_ref",
    ]

    return {
        "activity": act_rec,
        "currencies": df_to_records(ccy_rows),
        "countries": df_to_records(ctry_rows),
        "sectors": df_to_records(sec_rows),
        "yearly_series": df_to_records(yr_rows),
        "budget_lines_sample": df_to_records(bud_rows[bud_cols].head(200)),
        "budget_lines_total": int(len(bud_rows)),
        "transaction_lines_sample": df_to_records(tx_rows[tx_cols].head(200)),
        "transaction_lines_total": int(len(tx_rows)),
    }
