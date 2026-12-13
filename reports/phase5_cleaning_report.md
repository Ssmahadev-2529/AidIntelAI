# Phase 5: Data Cleaning & Quarantine Report

Generated: 2026-12-11T22:22:28

## Summary Table
| Dataset | Raw Rows | Clean Rows Written | Rejected Rows Quarantined | Notes |
|---|---:|---:|---:|---|
| **Activity** | 8,303 | 8,215 | 88 | Deduplicated keeping latest `last_updated_datetime`; normalized sectors (11,334 rows) & countries (15,219 rows) |
| **Budgets** | 63,169 | 62,465 | 704 | 41,016 effective budget rows + 21,449 superseded Original rows flagged |
| **Transactions** | 60,772 | 59,931 | 841 | Preserves accounting reversals (`<0`) with `is_reversal=true`; computes `gross_disbursement` & `net_disbursement` |

## Quarantine Breakdown
```json
{
  "budgets_rejected": [
    {
      "rejection_reason": "NEGATIVE_BUDGET_VALUE",
      "count": 514
    },
    {
      "rejection_reason": "DUPLICATE_BUDGET_RECORD",
      "count": 101
    },
    {
      "rejection_reason": "END_BEFORE_START",
      "count": 51
    },
    {
      "rejection_reason": "OUT_OF_RANGE_YEAR",
      "count": 38
    }
  ],
  "transactions_rejected": [
    {
      "rejection_reason": "EXACT_DUPLICATE_TRANSACTION",
      "count": 841
    }
  ]
}
```