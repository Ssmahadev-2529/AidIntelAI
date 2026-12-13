"""Historical Multi-Currency FX Service using authentic World Bank WDI / IMF IFS annual rates.

Strictly enforces:
- Never invents missing exchange rates.
- Reports unconverted native currency balances separately whenever a (currency, year) pair has no verified rate.
- Preserves full provenance (source, indicator, reference_date).
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from backend.app.core.config import settings
from backend.app.services.analytics_service import clean_value
from backend.app.services.data_store import DataStore


def _fx_dir() -> Path:
    return settings.base_dir / "data"


def load_fx_table() -> pd.DataFrame:
    path = _fx_dir() / "fx_rates_wdi.csv"
    if not path.exists():
        return pd.DataFrame(
            columns=["currency", "year", "lcu_per_usd", "usd_per_unit", "source", "reference_date"]
        )
    return pd.read_csv(path)


def load_fx_metadata() -> Dict[str, Any]:
    path = _fx_dir() / "fx_rates_metadata.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def get_fx_rates(currency: Optional[str] = None) -> Dict[str, Any]:
    df = load_fx_table()
    meta = load_fx_metadata()
    if currency:
        ccy = currency.strip().upper()
        df = df[df["currency"] == ccy]
    rows = [
        {k: clean_value(v) for k, v in rec.items()}
        for rec in df.sort_values(["currency", "year"], ascending=[True, False]).to_dict(orient="records")
    ]
    return {
        "metadata": meta,
        "total_rates": len(rows),
        "items": rows,
    }


def get_converted_usd_summary(
    store: DataStore,
    year_start: int = 2015,
    year_end: int = 2026,
    country: Optional[str] = None,
    sector: Optional[str] = None,
    donor: Optional[str] = None,
    search: Optional[str] = None,
) -> Dict[str, Any]:
    fx_df = load_fx_table()
    meta = load_fx_metadata()

    fact = store.fact_cy[
        (store.fact_cy["year"] >= year_start) & (store.fact_cy["year"] <= year_end)
    ].copy()

    if any(x and x.strip() for x in (country, sector, donor, search)):
        act = store.act_summary
        ids = set(act["iati_identifier"].unique())
        if country and country.strip():
            ctry = country.strip().upper()
            ids &= set(store.clean_countries[store.clean_countries["country_code"] == ctry]["iati_identifier"])
        if sector and sector.strip():
            sq = sector.strip().lower()
            ids &= set(
                act[
                    (act["primary_sector_code"].fillna("").str.lower() == sq)
                    | (act["primary_sector_name"].fillna("").str.lower().str.contains(sq, regex=False))
                ]["iati_identifier"]
            )
        if donor and donor.strip():
            dq = donor.strip().lower()
            ids &= set(
                act[
                    (act["reporting_org_ref"].fillna("").str.lower() == dq)
                    | (act["reporting_org_name"].fillna("").str.lower().str.contains(dq, regex=False))
                ]["iati_identifier"]
            )
        if search and search.strip():
            q = search.strip().lower()
            ids &= set(
                act[
                    act["iati_identifier"].str.lower().str.contains(q, na=False, regex=False)
                    | act["title_narrative"].fillna("").str.lower().str.contains(q, na=False, regex=False)
                ]["iati_identifier"]
            )
        fact = fact[fact["iati_identifier"].isin(ids)]

    if fact.empty:
        return {
            "year_start": year_start,
            "year_end": year_end,
            "methodology": "Annual historical conversion on (currency, year) using verified World Bank WDI PA.NUS.FCRF period-average rates. Missing rates remain UNCONVERTED.",
            "source_metadata": meta,
            "converted_usd_budget_subtotal": 0.0,
            "converted_usd_net_disbursement_subtotal": 0.0,
            "currencies": [],
            "unconverted_remainders": [],
        }

    merged = fact.merge(
        fx_df[["currency", "year", "lcu_per_usd", "usd_per_unit", "source", "reference_date"]],
        on=["currency", "year"],
        how="left",
    )
    merged["has_rate"] = merged["usd_per_unit"].notna() & (merged["usd_per_unit"] > 0)
    merged["converted_budget_usd"] = merged["effective_budget_amount"].where(
        ~merged["has_rate"], merged["effective_budget_amount"] * merged["usd_per_unit"]
    )
    merged.loc[~merged["has_rate"], "converted_budget_usd"] = 0.0

    merged["converted_disb_usd"] = merged["net_disbursement_amount"].where(
        ~merged["has_rate"], merged["net_disbursement_amount"] * merged["usd_per_unit"]
    )
    merged.loc[~merged["has_rate"], "converted_disb_usd"] = 0.0

    merged["unconverted_budget_native"] = merged["effective_budget_amount"].where(~merged["has_rate"], 0.0)
    merged["unconverted_disb_native"] = merged["net_disbursement_amount"].where(~merged["has_rate"], 0.0)

    by_ccy = (
        merged.groupby("currency", as_index=False)
        .agg(
            native_budget_total=("effective_budget_amount", "sum"),
            native_net_disbursement_total=("net_disbursement_amount", "sum"),
            converted_budget_usd=("converted_budget_usd", "sum"),
            converted_disbursement_usd=("converted_disb_usd", "sum"),
            unconverted_budget_native=("unconverted_budget_native", "sum"),
            unconverted_disbursement_native=("unconverted_disb_native", "sum"),
            rate_covered_rows=("has_rate", "sum"),
            total_rows=("has_rate", "count"),
        )
        .sort_values("converted_disbursement_usd", ascending=False)
    )

    by_ccy["coverage_pct"] = (
        (by_ccy["rate_covered_rows"] / by_ccy["total_rows"]) * 100.0
    ).round(2)
    for col in [
        "native_budget_total",
        "native_net_disbursement_total",
        "converted_budget_usd",
        "converted_disbursement_usd",
        "unconverted_budget_native",
        "unconverted_disbursement_native",
    ]:
        by_ccy[col] = by_ccy[col].round(2)

    unconv_rows = (
        merged[~merged["has_rate"]]
        .groupby(["currency", "year"], as_index=False)
        .agg(
            unconverted_budget_native=("effective_budget_amount", "sum"),
            unconverted_disbursement_native=("net_disbursement_amount", "sum"),
        )
        .sort_values(["currency", "year"])
    )
    unconv_rows = unconv_rows[
        (unconv_rows["unconverted_budget_native"].abs() > 0)
        | (unconv_rows["unconverted_disbursement_native"].abs() > 0)
    ]
    unconv_rows["reason"] = "No published WDI PA.NUS.FCRF annual FX rate for this (currency, year)"
    for col in ["unconverted_budget_native", "unconverted_disbursement_native"]:
        unconv_rows[col] = unconv_rows[col].round(2)

    converted_budget_subtotal = float(by_ccy["converted_budget_usd"].sum())
    converted_disb_subtotal = float(by_ccy["converted_disbursement_usd"].sum())

    return {
        "year_start": year_start,
        "year_end": year_end,
        "methodology": "Annual historical conversion joined strictly on (currency, year) using World Bank WDI / IMF IFS (PA.NUS.FCRF) period-average rates. Missing currency-year rates are never invented and remain listed separately in native units.",
        "source_metadata": meta,
        "converted_usd_budget_subtotal": round(converted_budget_subtotal, 2),
        "converted_usd_net_disbursement_subtotal": round(converted_disb_subtotal, 2),
        "currencies": [
            {k: clean_value(v) for k, v in rec.items()} for rec in by_ccy.to_dict(orient="records")
        ],
        "unconverted_remainders": [
            {k: clean_value(v) for k, v in rec.items()} for rec in unconv_rows.to_dict(orient="records")
        ],
    }
