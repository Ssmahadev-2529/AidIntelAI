"""In-memory Parquet and JSON report store loaded from verified PySpark outputs."""

import glob
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from backend.app.core.config import settings


def read_parquet_folder(folder: Path) -> pd.DataFrame:
    """Read all Snappy Parquet part files under a directory into a DataFrame."""
    files = sorted(glob.glob(str(folder / "*.parquet")))
    if not files:
        raise FileNotFoundError(f"Missing Parquet dataset at {folder}")
    return pd.read_parquet(files)


def read_json_file(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class DataStore:
    """Singleton cache over verified BDA-495 Parquet and report outputs."""

    def __init__(self) -> None:
        p = settings.processed_dir
        o = settings.output_dir
        r = settings.reports_dir

        # Processed clean & integrated tables
        self.clean_activity = read_parquet_folder(p / "clean" / "activity")
        self.clean_countries = read_parquet_folder(p / "clean" / "activity_countries")
        self.clean_sectors = read_parquet_folder(p / "clean" / "activity_sectors")
        self.clean_budgets = read_parquet_folder(p / "clean" / "budgets")
        self.clean_transactions = read_parquet_folder(p / "clean" / "transactions")

        self.act_summary = read_parquet_folder(p / "integrated" / "activity_currency_summary")
        self.fact_cy = read_parquet_folder(p / "integrated" / "activity_currency_year_fact")

        # Pre-computed Spark SQL output tables
        self.out_tables: Dict[str, pd.DataFrame] = {
            "budget_by_currency": read_parquet_folder(o / "budget" / "budget_by_currency"),
            "budget_by_country": read_parquet_folder(o / "budget" / "budget_by_country"),
            "budget_by_sector": read_parquet_folder(o / "budget" / "budget_by_sector"),
            "budget_by_donor": read_parquet_folder(o / "budget" / "budget_by_donor"),
            "budget_by_project": read_parquet_folder(o / "budget" / "budget_by_project"),
            "budget_by_year": read_parquet_folder(o / "budget" / "budget_by_year"),
            "tx_type_and_currency": read_parquet_folder(o / "transactions" / "tx_type_and_currency"),
            "tx_by_country": read_parquet_folder(o / "transactions" / "tx_by_country"),
            "tx_by_sector": read_parquet_folder(o / "transactions" / "tx_by_sector"),
            "tx_by_donor": read_parquet_folder(o / "transactions" / "tx_by_donor"),
            "tx_by_year": read_parquet_folder(o / "transactions" / "tx_by_year"),
            "utilization_overall_by_currency": read_parquet_folder(o / "utilization" / "utilization_overall_by_currency"),
            "utilization_by_donor": read_parquet_folder(o / "utilization" / "utilization_by_donor"),
            "utilization_by_sector": read_parquet_folder(o / "utilization" / "utilization_by_sector"),
            "utilization_by_year": read_parquet_folder(o / "utilization" / "utilization_by_year"),
            "unusual_funding_patterns": read_parquet_folder(o / "utilization" / "unusual_funding_patterns"),
            "rc_unbudgeted_donors": read_parquet_folder(o / "root_cause" / "rc_unbudgeted_donors"),
            "rc_period_mismatch": read_parquet_folder(o / "root_cause" / "rc_period_mismatch"),
            "rc_schedule_delays": read_parquet_folder(o / "root_cause" / "rc_schedule_delays"),
            "rc_budget_revisions": read_parquet_folder(o / "root_cause" / "rc_budget_revisions"),
            "rc_activity_status": read_parquet_folder(o / "root_cause" / "rc_activity_status"),
            "rc_multicountry_effects": read_parquet_folder(o / "root_cause" / "rc_multicountry_effects"),
            "rc_reversals_by_donor": read_parquet_folder(o / "root_cause" / "rc_reversals_by_donor"),
        }

        # Verified validation, cleaning, reconciliation, and join reports
        self.reports: Dict[str, Dict[str, Any]] = {
            "phase4": read_json_file(r / "phase4_financial_validation.json"),
            "phase5": read_json_file(r / "phase5_cleaning_report.json"),
            "phase6": read_json_file(r / "phase6_reconciliation.json"),
            "phase8": read_json_file(r / "phase8_root_cause_summary.json"),
            "join_feasibility": read_json_file(r / "join_feasibility.json"),
        }

        self.available_currencies = (
            self.act_summary.groupby("currency")["aligned_budget_2015_2026"]
            .sum()
            .sort_values(ascending=False)
            .index.tolist()
        )


@lru_cache(maxsize=1)
def get_data_store() -> DataStore:
    """Return cached singleton DataStore."""
    return DataStore()
