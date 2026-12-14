"""In-memory Parquet and JSON report store loaded from verified PySpark outputs."""

import gc
import glob
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from backend.app.core.config import settings


def read_parquet_folder(folder: Path, columns: Optional[List[str]] = None) -> pd.DataFrame:
    """Read all Snappy Parquet part files under a directory into a DataFrame."""
    files = sorted(glob.glob(str(folder / "*.parquet")))
    if not files:
        raise FileNotFoundError(f"Missing Parquet dataset at {folder}")
    return pd.read_parquet(files, columns=columns)


CLEAN_BUDGETS_COLS = [
    "iati_identifier",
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

CLEAN_TX_COLS = [
    "iati_identifier",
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

        # Processed clean & integrated tables (column-pruned for low cloud memory footprint)
        self.clean_activity = read_parquet_folder(p / "clean" / "activity")
        self.clean_countries = read_parquet_folder(p / "clean" / "activity_countries")
        self.clean_sectors = read_parquet_folder(p / "clean" / "activity_sectors")
        self.clean_budgets = read_parquet_folder(p / "clean" / "budgets", columns=CLEAN_BUDGETS_COLS)
        self.clean_transactions = read_parquet_folder(p / "clean" / "transactions", columns=CLEAN_TX_COLS)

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

        # Development Need & WDI integration Parquet tables (optional-safe load, < 2 MB RAM)
        dev_dir = o / "development_need"
        wdi_dir = settings.base_dir / "data" / "wdi"
        self.dev_tables: Dict[str, pd.DataFrame] = {}
        for tbl in (
            "country_need_and_aid_panel",
            "country_need_index_summary",
            "sector_need_mismatch",
            "regional_inequality_summary",
        ):
            folder = dev_dir / tbl
            self.dev_tables[tbl] = read_parquet_folder(folder) if any(folder.glob("*.parquet")) else pd.DataFrame()
        self.wdi_metadata: Dict[str, Any] = read_json_file(wdi_dir / "wdi_metadata.json")
        self.dev_pipeline_summary: Dict[str, Any] = read_json_file(dev_dir / "development_pipeline_summary.json")

        # Gold Medallion Stakeholder Network & Lineage Manifest (< 6 MB RAM)
        gold_dir = o / "gold"
        net_dir = gold_dir / "donor_recipient_network"
        self.donor_recipient_network = (
            read_parquet_folder(net_dir) if any(net_dir.glob("*.parquet")) else pd.DataFrame()
        )
        self.medallion_lineage: Dict[str, Any] = read_json_file(gold_dir / "medallion_lineage.json")

        # Subnational Geocoded Pins, Clusters & IATI Flow Separation (< 1 MB RAM)
        geo_dir = o / "geospatial_subnational"
        cl_dir = geo_dir / "subnational_location_clusters"
        fl_dir = geo_dir / "flow_separation_by_currency"
        pin_dir = geo_dir / "subnational_project_locations"
        self.subnational_clusters = read_parquet_folder(cl_dir) if any(cl_dir.glob("*.parquet")) else pd.DataFrame()
        self.flow_separation = read_parquet_folder(fl_dir) if any(fl_dir.glob("*.parquet")) else pd.DataFrame()
        self.subnational_pins = read_parquet_folder(pin_dir) if any(pin_dir.glob("*.parquet")) else pd.DataFrame()
        self.subnational_summary: Dict[str, Any] = read_json_file(geo_dir / "subnational_summary.json")

        # Real PySpark Performance Lab Benchmarks JSON
        self.spark_benchmarks: Dict[str, Any] = read_json_file(o / "spark_benchmark" / "spark_benchmarks.json")

        self.available_currencies = (
            self.act_summary.groupby("currency")["aligned_budget_2015_2026"]
            .sum()
            .sort_values(ascending=False)
            .index.tolist()
        )
        gc.collect()


@lru_cache(maxsize=1)
def get_data_store() -> DataStore:
    """Return cached singleton DataStore."""
    return DataStore()
