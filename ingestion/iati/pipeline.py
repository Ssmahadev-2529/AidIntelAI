"""Non-destructive incremental IATI ingestion pipeline with versioned snapshots."""

import datetime
import hashlib
import json
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from backend.app.core.config import settings
from backend.app.services.data_store import DataStore
from ingestion.validation.schema_validator import REQUIRED_COLUMNS, validate_incoming_dataframe


def _snapshots_root() -> Path:
    root = settings.base_dir / "ingestion_snapshots"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _row_fingerprints(df: pd.DataFrame, cols: List[str]) -> Dict[str, str]:
    """Compute stable SHA-256 digest per normalized record key."""
    if df.empty:
        return {}
    sub = df[cols].fillna("").astype(str)
    # Build composite hash per iati_identifier (for activity) or composite row hash
    digests: Dict[str, str] = {}
    for row_vals in sub.itertuples(index=False, name=None):
        ident = str(row_vals[0]).strip()
        joined = "|".join(row_vals)
        h = hashlib.sha256(joined.encode("utf-8")).hexdigest()
        digests[ident] = digests.get(ident, "") + h
    # Re-hash concatenated multi-row digests per activity
    return {k: hashlib.sha256(v.encode("utf-8")).hexdigest() for k, v in digests.items()}


def fetch_iati_datastore_feed(url: str, timeout: int = 15) -> bytes:
    """Retrieve remote IATI CSV/JSON resource over HTTPS without touching source files."""
    if not url.lower().startswith(("https://", "http://")):
        raise ValueError("Feed URL must use http:// or https://")
    req = urllib.request.Request(url, headers={"User-Agent": "AIDINTEL-BDA495-Ingestion/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def run_incremental_ingestion(
    incoming_df: pd.DataFrame,
    dataset_type: str,
    store: DataStore,
    source_label: str = "uploaded_csv",
) -> Dict[str, Any]:
    """Validate incoming batch, detect added/modified/unchanged records, archive versioned snapshot."""
    dtype = dataset_type.strip().lower()
    baseline_map = {
        "activity": store.clean_activity,
        "budgets": store.clean_budgets,
        "transactions": store.clean_transactions,
    }
    if dtype not in baseline_map:
        raise ValueError(f"Unsupported dataset_type '{dataset_type}'")

    baseline_df = baseline_map[dtype]
    valid_df, rejected_df, schema_errors = validate_incoming_dataframe(incoming_df, dtype)

    run_id = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ_%f")
    snap_dir = _snapshots_root() / run_id
    snap_dir.mkdir(parents=True, exist_ok=True)

    cols = REQUIRED_COLUMNS[dtype]
    added_ids: List[str] = []
    modified_ids: List[str] = []
    unchanged_ids: List[str] = []

    if not schema_errors and not valid_df.empty:
        base_fps = _row_fingerprints(baseline_df, cols)
        inc_fps = _row_fingerprints(valid_df, cols)

        for ident, fp in inc_fps.items():
            if ident not in base_fps:
                added_ids.append(ident)
            elif base_fps[ident] != fp:
                modified_ids.append(ident)
            else:
                unchanged_ids.append(ident)

        added_df = valid_df[valid_df["iati_identifier"].astype(str).str.strip().isin(added_ids)]
        modified_df = valid_df[valid_df["iati_identifier"].astype(str).str.strip().isin(modified_ids)]

        if not added_df.empty:
            added_df.to_parquet(snap_dir / "added.parquet", index=False)
        if not modified_df.empty:
            modified_df.to_parquet(snap_dir / "modified.parquet", index=False)

    if not rejected_df.empty:
        rejected_df.to_csv(snap_dir / "rejected.csv", index=False)

    report = {
        "run_id": run_id,
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "dataset_type": dtype,
        "source_label": source_label,
        "original_csvs_untouched": True,
        "schema_errors": schema_errors,
        "incoming_rows": int(len(incoming_df)),
        "valid_rows": int(len(valid_df)),
        "rejected_rows": int(len(rejected_df)),
        "added_identifiers": len(added_ids),
        "modified_identifiers": len(modified_ids),
        "unchanged_identifiers": len(unchanged_ids),
        "sample_added_ids": added_ids[:10],
        "sample_modified_ids": modified_ids[:10],
        "snapshot_path": str(snap_dir),
    }
    (snap_dir / "ingestion_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def list_ingestion_history(limit: int = 20) -> List[Dict[str, Any]]:
    root = _snapshots_root()
    reports: List[Dict[str, Any]] = []
    for p in sorted(root.glob("*/ingestion_report.json"), reverse=True)[:limit]:
        try:
            reports.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            continue
    return reports
