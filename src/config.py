"""Central configuration and IATI reference lookups for BDA-495."""

from pathlib import Path

# Project paths
BASE_DIR = Path(r"D:\Myprojects\BDA495")
ACTIVITY_CSV = BASE_DIR / "Activity.csv"
BUDGETS_CSV = BASE_DIR / "Budgets.csv"
TRANSACTIONS_CSV = BASE_DIR / "Transactions.csv"

PROCESSED_DIR = BASE_DIR / "processed"
CLEAN_DIR = PROCESSED_DIR / "clean"
REJECTED_DIR = PROCESSED_DIR / "rejected"
INTEGRATED_DIR = PROCESSED_DIR / "integrated"

REPORTS_DIR = BASE_DIR / "reports"
OUTPUT_DIR = BASE_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"
DASHBOARD_DIR = BASE_DIR / "dashboard"

# Ensure output directories exist
for _d in (
    PROCESSED_DIR,
    CLEAN_DIR,
    REJECTED_DIR,
    INTEGRATED_DIR,
    REPORTS_DIR,
    OUTPUT_DIR,
    LOGS_DIR,
    DASHBOARD_DIR,
):
    _d.mkdir(parents=True, exist_ok=True)

# Runtime environment for PySpark on Windows 11 (16 GB RAM)
JAVA_HOME = r"C:\Program Files\Eclipse Adoptium\jdk-17.0.21.10002-hotspot"
SPARK_MASTER = "local[4]"
SPARK_DRIVER_MEMORY = "6g"
SPARK_DRIVER_MAX_RESULT_SIZE = "1g"
SPARK_SHUFFLE_PARTITIONS = 16

# Valid analytical period boundaries (established in Phase 1 inspection)
MIN_VALID_BUDGET_YEAR = 1990
MAX_VALID_BUDGET_YEAR = 2055
ALIGNED_START_YEAR = 2015
ALIGNED_END_YEAR = 2026

# Official IATI Standard v2.03 Reference Codelists
IATI_ACTIVITY_STATUS = {
    "1": "Pipeline / Identification",
    "2": "Implementation",
    "3": "Finalisation",
    "4": "Closed",
    "5": "Cancelled",
    "6": "Suspended",
}

IATI_BUDGET_TYPE = {
    "1": "Original",
    "2": "Revised",
}

IATI_BUDGET_STATUS = {
    "1": "Indicative",
    "2": "Committed",
}

IATI_TRANSACTION_TYPE = {
    "1": "Incoming Funds",
    "2": "Outgoing Commitment",
    "3": "Disbursement",
    "4": "Expenditure",
    "5": "Interest Payment",
    "6": "Loan Repayment",
    "7": "Reimbursement",
    "8": "Purchase of Equity",
    "9": "Sale of Equity",
    "10": "Credit Guarantee",
    "11": "Incoming Commitment",
    "12": "Outgoing Pledge",
    "13": "Incoming Pledge",
}

IATI_DATE_TYPE = {
    "1": "Planned Start",
    "2": "Actual Start",
    "3": "Planned End",
    "4": "Actual End",
}

# Pruned column lists for memory-efficient Spark CSV reading
ACTIVITY_PRUNED_COLS = [
    "iati_identifier",
    "dataset_version",
    "dataset_generated_datetime",
    "last_updated_datetime",
    "default_currency",
    "humanitarian",
    "hierarchy",
    "budget_not_provided",
    "reporting_org_ref",
    "reporting_org_type",
    "reporting_org_narrative",
    "title_narrative",
    "activity_status_code",
    "activity_date_type",
    "activity_date_iso_date",
    "activity_scope_code",
    "recipient_country_code",
    "recipient_country_percentage",
    "recipient_country_narrative",
    "recipient_region_code",
    "recipient_region_narrative",
    "sector_vocabulary",
    "sector_code",
    "sector_percentage",
    "sector_narrative",
    "transaction_transaction_type_code",
]

BUDGET_PRUNED_COLS = [
    "iati_identifier",
    "default_currency",
    "reporting_org_ref",
    "reporting_org_narrative",
    "budget_type",
    "budget_status",
    "budget_period_start_iso_date",
    "budget_period_end_iso_date",
    "budget_value",
    "budget_value_currency",
    "budget_value_value_date",
]

TRANSACTION_PRUNED_COLS = [
    "iati_identifier",
    "default_currency",
    "reporting_org_ref",
    "reporting_org_narrative",
    "transaction_ref",
    "transaction_humanitarian",
    "transaction_transaction_type_code",
    "transaction_transaction_date_iso_date",
    "transaction_value",
    "transaction_value_currency",
    "transaction_value_value_date",
    "transaction_description_narrative",
    "transaction_provider_org_ref",
    "transaction_provider_org_type",
    "transaction_provider_org_narrative",
    "transaction_receiver_org_ref",
    "transaction_receiver_org_type",
    "transaction_receiver_org_narrative",
    "transaction_disbursement_channel_code",
    "transaction_sector_vocabulary",
    "transaction_sector_code",
    "transaction_recipient_country_code",
    "transaction_flow_type_code",
    "transaction_finance_type_code",
    "transaction_aid_type_code",
]
