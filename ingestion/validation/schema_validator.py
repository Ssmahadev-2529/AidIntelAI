"""Schema and value validation for incoming IATI incremental CSV batches."""

from typing import Dict, List, Tuple

import pandas as pd

REQUIRED_COLUMNS: Dict[str, List[str]] = {
    "activity": ["iati_identifier", "title_narrative", "reporting_org_ref"],
    "budgets": ["iati_identifier", "budget_value_num", "effective_currency"],
    "transactions": ["iati_identifier", "tx_value_num", "effective_currency", "tx_type_code"],
}


def validate_incoming_dataframe(
    df: pd.DataFrame,
    dataset_type: str,
) -> Tuple[pd.DataFrame, pd.DataFrame, List[str]]:
    """Validate incoming CSV rows; return (valid_df, rejected_df, schema_errors)."""
    dtype = dataset_type.strip().lower()
    if dtype not in REQUIRED_COLUMNS:
        raise ValueError(f"Unsupported dataset_type '{dataset_type}'. Expected one of {list(REQUIRED_COLUMNS)}")

    req = REQUIRED_COLUMNS[dtype]
    missing_cols = [c for c in req if c not in df.columns]
    if missing_cols:
        return pd.DataFrame(), df.copy(), [f"Missing required columns: {missing_cols}"]

    work = df.copy()
    reasons = pd.Series("", index=work.index, dtype="object")

    id_missing = work["iati_identifier"].isna() | (work["iati_identifier"].astype(str).str.strip() == "")
    reasons = reasons.where(~id_missing, reasons + "MISSING_IDENTIFIER;")

    if dtype == "budgets":
        amt = pd.to_numeric(work["budget_value_num"], errors="coerce")
        bad_amt = amt.isna() | (amt < 0)
        reasons = reasons.where(~bad_amt, reasons + "INVALID_OR_NEGATIVE_BUDGET;")
        work["budget_value_num"] = amt
        bad_ccy = work["effective_currency"].isna() | (work["effective_currency"].astype(str).str.len() != 3)
        reasons = reasons.where(~bad_ccy, reasons + "INVALID_CURRENCY;")
    elif dtype == "transactions":
        amt = pd.to_numeric(work["tx_value_num"], errors="coerce")
        bad_amt = amt.isna()
        reasons = reasons.where(~bad_amt, reasons + "INVALID_TRANSACTION_AMOUNT;")
        work["tx_value_num"] = amt
        bad_ccy = work["effective_currency"].isna() | (work["effective_currency"].astype(str).str.len() != 3)
        reasons = reasons.where(~bad_ccy, reasons + "INVALID_CURRENCY;")

    is_invalid = reasons != ""
    rejected = work[is_invalid].copy()
    if not rejected.empty:
        rejected["rejection_reason"] = reasons[is_invalid].str.rstrip(";")
    valid = work[~is_invalid].copy()
    return valid, rejected, []
