"""Authoritative World Bank WDI (World Development Indicators) fetcher with provenance.

Retrieves real multi-year observations (2010-2025) from https://api.worldbank.org/v2/
for all country codes present in the IATI clean dataset, preserving missing observations
strictly as nulls (never fabricated or interpolated) and recording full retrieval metadata.
"""

import datetime
import glob
import json
import time
import urllib.request
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from backend.app.services.need_scoring import WDI_INDICATORS, WdiIndicatorSpec
from src import config

WDI_DIR = config.BASE_DIR / "data" / "wdi"


def _fetch_json_with_retry(url: str, retries: int = 4, timeout: int = 35) -> Any:
    last_err: Optional[Exception] = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "AIDINTEL-BDA495-WDI/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed fetching World Bank API after {retries} retries ({url}): {last_err}")


def _load_iati_country_codes() -> List[str]:
    files = sorted(glob.glob(str(config.CLEAN_DIR / "activity_countries" / "*.parquet")))
    if not files:
        raise FileNotFoundError("Missing processed/clean/activity_countries/*.parquet; run Phase 5 cleaning first.")
    df = pd.read_parquet(files, columns=["country_code"])
    return sorted(df["country_code"].dropna().astype(str).str.upper().unique().tolist())


def fetch_wdi_countries(iati_iso2: List[str]) -> pd.DataFrame:
    """Retrieve official World Bank country metadata for all 185 IATI recipient codes."""
    url = "https://api.worldbank.org/v2/country?format=json&per_page=500"
    payload = _fetch_json_with_retry(url)
    catalog = payload[1] if isinstance(payload, list) and len(payload) > 1 else []
    by_iso2 = {
        str(row.get("iso2Code", "")).upper(): row
        for row in catalog
        if row.get("iso2Code") and row.get("region", {}).get("id") != "NA"
    }

    records: List[Dict[str, Any]] = []
    for code in iati_iso2:
        info = by_iso2.get(code)
        if info:
            records.append({
                "country_code": code,
                "iso3_code": info.get("id"),
                "country_name": info.get("name"),
                "region_code": info.get("region", {}).get("id"),
                "region_name": info.get("region", {}).get("value"),
                "income_level_code": info.get("incomeLevel", {}).get("id"),
                "income_level_name": info.get("incomeLevel", {}).get("value"),
                "lending_type": info.get("lendingType", {}).get("value"),
                "wdi_matched": True,
            })
        else:
            records.append({
                "country_code": code,
                "iso3_code": None,
                "country_name": None,
                "region_code": None,
                "region_name": "Unmapped Territory / Non-WDI Economy",
                "income_level_code": None,
                "income_level_name": "Unclassified",
                "lending_type": None,
                "wdi_matched": False,
            })
    return pd.DataFrame(records)


def fetch_wdi_indicator_panel(
    spec: WdiIndicatorSpec,
    valid_iso2: set[str],
    date_range: str = "2010:2025",
) -> pd.DataFrame:
    """Fetch paginated real observations for one WDI indicator; drop missing values honestly."""
    all_rows: List[Dict[str, Any]] = []
    page = 1
    total_pages = 1
    while page <= total_pages:
        url = (
            f"https://api.worldbank.org/v2/country/all/indicator/{spec.indicator_code}"
            f"?source=2&format=json&date={date_range}&per_page=5000&page={page}"
        )
        payload = _fetch_json_with_retry(url)
        if not isinstance(payload, list) or len(payload) < 2 or payload[1] is None:
            break
        meta = payload[0] or {}
        total_pages = int(meta.get("pages", 1) or 1)
        for item in payload[1]:
            c_obj = item.get("country") or {}
            iso2 = str(c_obj.get("id", "")).upper()
            val = item.get("value")
            if iso2 not in valid_iso2 or val is None:
                continue
            try:
                year = int(item.get("date"))
                num_val = float(val)
            except (TypeError, ValueError):
                continue
            all_rows.append({
                "country_code": iso2,
                "country_iso3": str(item.get("countryiso3code") or "").upper() or None,
                "indicator_code": spec.indicator_code,
                "indicator_name": spec.indicator_name,
                "domain": spec.domain,
                "unit": spec.unit,
                "direction": spec.direction,
                "year": year,
                "value": num_val,
                "source": "World Bank WDI (API v2, source=2)",
            })
        page += 1
    return pd.DataFrame(all_rows)


def ingest_wdi_development_data(date_range: str = "2010:2025") -> Dict[str, Any]:
    """Fetch and persist WDI country metadata, indicator panel, and provenance JSON under data/wdi/."""
    WDI_DIR.mkdir(parents=True, exist_ok=True)
    retrieved_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()

    iati_iso2 = _load_iati_country_codes()
    countries_df = fetch_wdi_countries(iati_iso2)
    matched_iso2 = set(countries_df[countries_df["wdi_matched"]]["country_code"].tolist())

    frames: List[pd.DataFrame] = []
    coverage_summary: List[Dict[str, Any]] = []

    for spec in WDI_INDICATORS:
        df_ind = fetch_wdi_indicator_panel(spec, valid_iso2=matched_iso2, date_range=date_range)
        frames.append(df_ind)
        cov_countries = int(df_ind["country_code"].nunique()) if not df_ind.empty else 0
        min_yr = int(df_ind["year"].min()) if not df_ind.empty else None
        max_yr = int(df_ind["year"].max()) if not df_ind.empty else None
        coverage_summary.append({
            **asdict(spec),
            "observations": int(len(df_ind)),
            "countries_with_data": cov_countries,
            "missing_from_185_iati": len(iati_iso2) - cov_countries,
            "year_min": min_yr,
            "year_max": max_yr,
        })

    panel_df = pd.concat([f for f in frames if not f.empty], ignore_index=True)
    panel_df["retrieved_utc"] = retrieved_utc

    countries_path = WDI_DIR / "wdi_countries.parquet"
    panel_path = WDI_DIR / "wdi_indicators.parquet"
    catalog_path = WDI_DIR / "wdi_indicator_catalog.json"
    meta_path = WDI_DIR / "wdi_metadata.json"

    countries_df.to_parquet(countries_path, index=False)
    panel_df.to_parquet(panel_path, index=False)
    catalog_path.write_text(json.dumps([asdict(s) for s in WDI_INDICATORS], indent=2), encoding="utf-8")

    unmatched = countries_df[~countries_df["wdi_matched"]]["country_code"].tolist()
    meta = {
        "source": "World Bank Open Data API v2 (World Development Indicators, source=2)",
        "api_base": "https://api.worldbank.org/v2/",
        "retrieved_utc": retrieved_utc,
        "date_range": date_range,
        "iati_recipient_countries_total": len(iati_iso2),
        "wdi_matched_countries": len(matched_iso2),
        "unmatched_non_wdi_territories": unmatched,
        "total_non_null_observations": int(len(panel_df)),
        "missing_data_policy": (
            "Missing country-year observations are preserved strictly as nulls and are never fabricated "
            "or filled with synthetic cross-country averages."
        ),
        "indicators": coverage_summary,
    }
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


if __name__ == "__main__":
    summary = ingest_wdi_development_data()
    print(json.dumps({
        "retrieved_utc": summary["retrieved_utc"],
        "matched": summary["wdi_matched_countries"],
        "unmatched": summary["unmatched_non_wdi_territories"],
        "total_obs": summary["total_non_null_observations"],
        "indicators": [(i["indicator_code"], i["countries_with_data"], i["observations"]) for i in summary["indicators"]],
    }, indent=2))
