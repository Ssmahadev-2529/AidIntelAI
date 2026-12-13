# BDA-495 – Final Project Audit Report

**Project:** PySpark-Based Root-Cause Analysis of Development Aid Flows (Theme: Governance)  
**Project Directory:** `D:\Myprojects\BDA495`  
**Audit Date:** 2026-12-11  
**Final Audit Status:** **PASS WITH ISSUES** *(All functional, PySpark, reconciliation, root-cause, and dashboard tests pass cleanly after fixes; non-blocking environmental/data-coverage caveats are documented in Section 8.)*

---

## 1. Project Completion Status

All nine project phases and required deliverables inside `D:\Myprojects\BDA495` are complete and verified:
- **Phase 1–3 (Inspection, Schema Mapping & Join Feasibility)**: Completed with per-dataset profiles and master validation report in `reports/`.
- **Phase 4–5 (Financial Validation & Cleaning)**: Completed via `src/data_validation.py` and `src/data_cleaning.py` with clean and quarantined Parquet layers under `processed/`.
- **Phase 6 (Integration & Reconciliation)**: Completed via `src/data_integration.py` with source-to-integrated reconciliation passing across all 16 currencies.
- **Phase 7–8 (Big Data Analytics & Root-Cause Analysis)**: Completed via `src/budget_analysis.py`, `src/transaction_analysis.py`, `src/root_cause_analysis.py`, and orchestrated end-to-end by `src/main.py`.
- **Phase 9 (Interactive Dashboard)**: Completed via `dashboard/app.py` (Streamlit + Plotly, 9 tabs, interactive filters).

---

## 2. Dataset Verification Results

All three original IATI Datastore CSV files were verified untouched (original sizes and modification timestamps unchanged) and directly ingested by the pipeline:

| Dataset | Exact Size (Bytes) | Raw Rows | Clean Rows | Quarantined Rows | Conservation Check (`Raw == Clean + Rejected`) |
|---|---:|---:|---:|---:|---|
| `Activity.csv` | `77,130,294` (73.56 MB) | **8,303** | **8,215** | **88** | `8,303 == 8,215 + 88` (Exact) |
| `Budgets.csv` | `1,294,652,371` (1.21 GiB) | **63,169** | **62,465** | **704** | `63,169 == 62,465 + 704` (Exact) |
| `Transactions.csv` | `922,823,608` (880.07 MB) | **60,772** | **59,931** | **841** | `60,772 == 59,931 + 841` (Exact) |

### Key Verification Checks
- **Duplicate Handling**:
  - `Activity.csv`: Deduplicated on trimmed `iati_identifier` keeping the latest `last_updated_datetime` (`8,303 -> 8,215`); `88` superseded/duplicate rows quarantined to `processed/rejected/activity/`. Stray `\ufeff` UTF-8 BOMs stripped from identifiers/org refs.
  - `Budgets.csv`: `101` duplicate budget records quarantined (`DUPLICATE_BUDGET_RECORD`). Also resolved `21,449` superseded `Original (1)` rows where a `Revised (2)` entry existed for the same `(iati_identifier, period_start_date, period_end_date, effective_currency)`, preventing double counting while keeping `108` multi-tranche periods (same period, multiple `budget_type=2` tranches).
  - `Transactions.csv`: `841` exact full-row duplicates quarantined (`EXACT_DUPLICATE_TRANSACTION`).
- **Missing Values & Currency Fallback**:
  - `budget_value_currency` (missing on `1,836` rows) and `transaction_value_currency` (missing on `27,704` rows) fall back to `default_currency`, yielding **0** missing effective currencies across all clean rows.
  - `transaction_recipient_country_code` (`99.97%` missing) and `transaction_sector_code` (`99.36%` missing) properly inherit Activity-level country and OECD DAC sector (`sector_vocabulary = '1'`) weights.
- **Date Validation**:
  - `Budgets.csv`: `51` rows with `end < start` (`END_BEFORE_START`) and `38` sentinel-year rows (`1900`, `9999` via `OUT_OF_RANGE_YEAR`) quarantined.
  - `Transactions.csv`: `0` invalid dates; verified span `2015-01-01` to `2026-12-08`.
- **Negative Values & Accounting Reversals**:
  - `Budgets.csv`: All `540` raw negative rows were quarantined (`514` under `NEGATIVE_BUDGET_VALUE` + `26` overlapping `END_BEFORE_START`).
  - `Transactions.csv`: All `2,096` raw negative reversals reconcile as `1,935` retained in `processed/clean/transactions/` (with `is_reversal = true`, separating `gross_disbursement` from `net_disbursement`) + `161` exact duplicates quarantined (`1,935 + 161 = 2,096`).

---

## 3. PySpark Implementation Verification

- **Genuine Distributed Processing**:
  - `src/spark_session.py` configures Apache PySpark `4.3.0` (`local[4]`, `6g` driver memory, `spark.sql.shuffle.partitions=16`, Adaptive Query Execution enabled) suitable for 16 GB RAM.
  - `read_csv_pruned` reads CSVs in parallel (`multiLine=false`, verified row-identical to `multiLine=true` in Phase 1) and immediately projects only required columns (`26` of `305` for Activity, `11` of `267` for Budgets, `25` of `298` for Transactions).
  - Distributed joins, window deduplication, array zip/explode normalization, and Spark SQL analytical queries execute in PySpark without loading raw CSVs into Pandas.
- **Windows Parquet Persistence & Memory Safety**:
  - Because `winutils.exe` and `hadoop.dll` are absent on the host Windows environment, Hadoop's native `RawLocalFileSystem` fails on directory writes/listings. `src/spark_session.py` implements `write_parquet()` via `df.mapInArrow(...)` + PyArrow Snappy compression across partitions (without collecting data to the driver) and `read_parquet()` via explicit file lists.
  - `.toPandas()` in `_export_table` (`budget_analysis.py`, `transaction_analysis.py`, `root_cause_analysis.py`) is only invoked on final aggregated summary tables (largest table: `budget_by_project` at `1.07 MB`), never on raw datasets.
- **Re-runnability**: Verified by running `python -m src.main` end-to-end from scratch (`Duration: 339.79s`, `exit code 0`).

---

## 4. Data Cleaning Summary

- **Normalized Sector & Country Conservation**:
  - `processed/clean/activity_sectors/` (`11,334` rows) filters to OECD DAC vocabulary `1` when available and normalizes `sector_weight` so every activity sums to `1.0` (`0` activities with weight sum `!= 1.0`, `0` activities missing).
  - `processed/clean/activity_countries/` (`15,219` rows) normalizes `country_weight` across single-country (`IN` = `100%`) and multi-country projects (`0` activities missing).
- **Anti-Fanout Integration (`reports/phase6_reconciliation.md`)**:
  - Independent `(iati_identifier, currency, year)` pre-aggregations avoid the `1,224,384`-row Budgets × Transactions Cartesian explosion.
  - Source-to-integrated reconciliation **PASSED** across all 16 currencies (`max_budget_reconciliation_diff = 1.53e-05`, `max_tx_reconciliation_diff = 4.58e-05`).

---

## 5. Financial Analysis Verification

Independent verification confirmed all denominators, conservation of totals, and currency isolation:
- **No Cross-Currency Mixing**: All 16 currencies (`USD`, `EUR`, `GBP`, `CAD`, `INR`, `KRW`, `NOK`, `DKK`, `AUD`, `SEK`, `PKR`, `CHF`, `XDR`, `IDR`, `NGN`, `VND`) are stratified independently.
- **Weight Conservation**: `SUM(weighted_total_budget)` in `budget_by_country` and `budget_by_sector` matches `budget_by_currency` within `±0.03` rounding across all 11 budgeted currencies (`±0.02` for transactions across all 15 transaction currencies).
- **Denominator Alignment (`utilization_overall_by_currency.csv`)**: Utilization % and Funding Gap are computed **only** on `ALIGNED_COMPARABLE` records (`aligned_budget_2015_2026 > 0` within `2015–2026`), matching `utilization_by_donor` and `utilization_by_sector` sums identically:
  - **USD** (`1,763` comparable activities): Budget = `USD 30,415,586,111.78`, Net Disbursement = `USD 36,469,695,973.17`, Gap = `USD -6,054,109,861.39`, Utilization = `119.90%`.
  - **EUR** (`607` comparable activities): Budget = `EUR 10,154,434,188.93`, Net Disbursement = `EUR 6,732,466,880.23`, Gap = `EUR 3,421,967,308.70`, Utilization = `66.30%`.
  - **GBP** (`783` comparable activities): Budget = `GBP 1,754,910,997.61`, Net Disbursement = `GBP 1,159,868,854.18`, Gap = `GBP 595,042,143.43`, Utilization = `66.09%`.
  - **CAD** (`146` comparable activities): Budget = `CAD 2,141,750,704.01`, Net Disbursement = `CAD 2,106,918,975.98`, Gap = `CAD 34,831,728.03`, Utilization = `98.37%`.
  - **INR** (`5` comparable activities): Budget = `INR 960,044,204.00`, Net Disbursement = `INR 1,010,299,325.00`, Gap = `INR -50,255,121.00`, Utilization = `105.23%`.
- **Unbudgeted Disbursements & Out-of-Window Budgets**: Separated cleanly (`USD 39,023,456,674.39` unbudgeted disbursements across `3,481` USD activities; `USD 17,507,638,286.19` out-of-window budgets).
- **Transaction Type Scope**: Verified `100%` of `Transactions.csv` (`59,931` clean rows) represents IATI Code `3` (Disbursement); other IATI types (`2` Commitments, `4` Expenditures, `5` Interest) are documented solely from `Activity.csv` embedded arrays for context.

---

## 6. Root-Cause Analysis Verification

All root-cause tables (`output/root_cause/*.parquet`) and `reports/phase8_root_cause_report.md` were audited. Findings strictly avoid attributing gaps to corruption or misuse and distinguish confirmed facts from candidate explanations:

| Driver | Observed Evidence & Values (USD unless noted) | Possible Explanation | Limitations & Verification Status |
|---|---|---|---|
| **Unbudgeted Donor Reporting** (`rc_unbudgeted_donors`) | `USD 39.02B` across `3,481` activities without matching period budgets (led by Asian Development Bank: `336` USD activities = `USD 30.81B`, `28` INR activities = `INR 10.10B`; World Bank zero-aligned-budget: `64` activities = `USD 3.05B`; Denmark: `85` DKK activities = `DKK 2.02B`). | Multilateral/bilateral publishers and platforms (e.g., GlobalGiving) often omit `<budget>` XML blocks or report zero-value future placeholders while publishing disbursements. | **Confirmed fact** in `Budgets.csv`/`Transactions.csv`; publisher reporting policy is inferred (hypothesis). |
| **Budget Revisions** (`rc_budget_revisions`) | Across `238` USD activities with paired Original (`1`) & Revised (`2`) entries in `2015–2026` (`14,415` periods): Original = `USD 50,413,920,432.49`, Revised = `USD 22,406,775,642.23` (delta = `USD -28.01B`, `-55.55%`; `78` upward vs `8,206` downward). | Downward revisions or restructurings lower Revised baselines while disbursements continue near Original commitments, causing `>100%` utilization vs Revised budgets (e.g., World Bank `119.90%` overall USD utilization). | **Confirmed fact** after fixing `SUM` multi-tranche aggregation; restructuring rationale is a hypothesis without reading project narratives. |
| **Reporting-Period Horizon Mismatch** (`rc_period_mismatch`) | Out of `USD 47.92B` effective budget, `USD 5.98B` precedes `2015` and `USD 11.53B` follows `2026` (`36.53%` outside `Transactions.csv`'s `2015–2026` extract). | Multi-year credits carry legacy pre-2015 and post-2026 schedules outside the 2015–2026 transaction export window. | **Confirmed fact** (`min_tx_date = 2015-01-01`, `max_tx_date = 2026-12-08`). |
| **Activity Lifecycle Status** (`rc_activity_status`) | USD `Pipeline` (`1`, `94` acts): `0.75%` utilization; `Closed` (`4`, `609` acts): `71.17%`; `Implementation` (`2`, `672` acts): `109.93%`; `Finalisation` (`3`, `388` acts): `132.73%`. | Pipeline and early-implementation activities have planned budgets ahead of disbursements; Finalisation activities reflect multi-year cumulative disbursements vs revised budgets. | **Confirmed pattern**; exact project-by-project closure timing requires narrative audit. |
| **Schedule Delays** (`rc_schedule_delays`) | USD `ON_TIME_OR_EARLY`: `119.35%` (`1,142` acts); `MODERATE_DELAY (1-180d)`: `131.06%` (`224` acts); `MAJOR_DELAY (>180d)`: `131.26%` (`346` acts); `MISSING_DATES`: `59.43%` (`51` acts). | Extended end dates allow disbursements over longer periods or coincide with revised-down budgets; missing-date projects show substantially lower recorded utilization. | **Observed correlation / Partial hypothesis** (`COALESCE(end_delay, start_delay)` mixes start & end variance and lacks quarterly target schedules). |

---

## 7. Dashboard Verification (`dashboard/app.py`)

Verified all **9 tabs** (`Executive Summary`, `Country-wise Funding`, `Sector-wise Funding`, `Donor Contributions`, `Budget vs Disbursement`, `Funding Gap Analysis`, `Yearly Trends`, `Root-Cause Investigation`, `Data Quality Report`) and interactive sidebar filters (`Currency`, `Recipient Country`, `Primary Sector`, `Donor`, `Year Range`, `Activity Search`) via `streamlit.testing.v1.AppTest`:
- **USD Default (`2015–2026`)**: `Effective Budget = USD 30.42B`, `Total Net Disbursements = USD 75.49B`, `Comparable Budget = USD 30.42B`, `Comparable Funding Gap = USD -6.05B`, `Comparable Utilization = 119.90%` — matches `utilization_overall_by_currency.csv` and `phase6_reconciliation.md` exactly.
- **EUR Filter**: `Effective Budget = EUR 10.15B`, `Total Net Disbursements = EUR 7.56B`, `Comparable Gap = EUR 3.42B`, `Utilization = 66.30%` — exact match.
- **Pre-2015 Comparability Guard (`2008–2026` USD)**: `Effective Budget = USD 36.08B` (reflecting selected years), while `Comparable Budget = USD 30.42B` and `Comparable Utilization = 119.90%` remain strictly bounded to `2015–2026` after fix.
- **Edge Cases (`XDR` with 0 budgets; empty search `NO_SUCH_ID_999`)**: Both render cleanly with `0` exceptions.

---

## 8. Errors and Limitations

1. **Multi-Tranche Revision Aggregation Bug (Fixed)**: `rc_budget_revisions` originally used `MAX(...)` per period instead of `SUM(...)`, understating paired USD Original (`$50.39B` vs `$50.41B`) and Revised (`$22.40B` vs `$22.41B`) totals on `108` multi-tranche periods. Fixed and re-executed.
2. **Dashboard Year-Slider Comparability Leak (Fixed)**: When the sidebar Year Range slider was dragged before `2015` (e.g., `2008–2026`), `dashboard/app.py` previously included pre-2015 budgets in the Utilization denominator even though `Transactions.csv` begins on `2015-01-01`. Fixed to enforce the `2015–2026` intersection for comparable metrics.
3. **Windows Hadoop Native Binary Absence (Workaround in Place)**: System `JAVA_HOME` pointed to a missing JDK path, `HADOOP_HOME` lacked `winutils.exe`/`hadoop.dll`, and `Budgets.csv` on disk is `1.21 GiB` (`1,294,652,371` bytes) rather than ~5 GB. Handled cleanly via `src/spark_session.py` (`mapInArrow` Parquet writer + explicit file-list reader).
4. **Source Dataset Scope Limitations (Non-Fixable External Data Constraints)**:
   - `Transactions.csv` contains **only** Disbursements (`type = 3`) for `2015–2026`; commitments/expenditures/pre-2015 transactions are not present in `Transactions.csv`.
   - `41.74%` of activities (`3,429`) have no rows in `Budgets.csv`, and no FX conversion rates exist across the 16 currencies.
   - Some DAC codes lack narrative labels in `Activity.csv` (displayed transparently as `DAC-<code>`).

---

## 9. Corrections Made During Audit

1. `D:\Myprojects\BDA495\src\root_cause_analysis.py`: Changed `MAX(...)` to `SUM(...)` in `rc_budget_revisions` so multi-tranche periods aggregate accurately, and updated Driver D commentary to reflect observed schedule-delay utilization accurately with limitations.
2. `D:\Myprojects\BDA495\dashboard\app.py`: Enforced the `2015–2026` intersection on comparable Budget/Gap/Utilization calculations when the Year Range slider extends outside `2015–2026`.
3. `D:\Myprojects\BDA495\src\data_cleaning.py`: Removed an unused empty loop left in `clean_activity_dataset`.

---

## 10. Final Conclusion & Run Reference

The **BDA-495** pipeline and Streamlit dashboard accurately process the real-world IATI datasets using memory-efficient PySpark, pass 100% row-count and financial reconciliation checks across all 16 currencies, avoid Cartesian double-counting and cross-currency distortion, and present evidence-backed root-cause diagnostics.

### Exact Commands
- **Run End-to-End PySpark Pipeline (Phases 4–8)**:
  ```powershell
  cd D:\Myprojects\BDA495
  $env:PYTHONPATH = "D:\Myprojects\BDA495"
  C:\Users\ssmah\.venvs\bda495\Scripts\python.exe -m src.main
  ```
- **Launch Interactive Streamlit Dashboard (Phase 9)**:
  ```powershell
  cd D:\Myprojects\BDA495
  C:\Users\ssmah\.venvs\bda495\Scripts\streamlit.exe run dashboard\app.py
  ```

### Verified Output & Deliverable Locations
- **Code & Config**: `D:\Myprojects\BDA495\src\` (`config.py`, `spark_session.py`, `data_validation.py`, `data_cleaning.py`, `data_integration.py`, `budget_analysis.py`, `transaction_analysis.py`, `root_cause_analysis.py`, `main.py`), `D:\Myprojects\BDA495\dashboard\app.py`, `D:\Myprojects\BDA495\requirements.txt`, `D:\Myprojects\BDA495\README.md`.
- **Processed Parquet Layers (`D:\Myprojects\BDA495\processed\`)**:
  - `clean\` (`activity`, `activity_countries`, `activity_sectors`, `budgets`, `transactions`)
  - `rejected\` (`activity`, `budgets`, `transactions`)
  - `integrated\` (`budget_activity_currency_year`, `tx_activity_currency_year`, `activity_currency_year_fact`, `activity_currency_summary`)
- **Analytical Outputs (`D:\Myprojects\BDA495\output\`, Parquet + CSV)**:
  - `budget\` (`budget_by_currency`, `budget_by_country`, `budget_by_sector`, `budget_by_donor`, `budget_by_project`, `budget_by_year`)
  - `transactions\` (`tx_type_and_currency`, `tx_by_country`, `tx_by_sector`, `tx_by_donor`, `tx_by_year`)
  - `utilization\` (`utilization_overall_by_currency`, `utilization_by_donor`, `utilization_by_sector`, `utilization_by_year`, `unusual_funding_patterns`)
  - `root_cause\` (`rc_unbudgeted_donors`, `rc_period_mismatch`, `rc_schedule_delays`, `rc_budget_revisions`, `rc_activity_status`, `rc_multicountry_effects`, `rc_reversals_by_donor`)
- **Reports & Logs**: `D:\Myprojects\BDA495\FINAL_AUDIT_REPORT.md`, `D:\Myprojects\BDA495\reports\` (`phase1_validation_report.md`, `activity_profile.*`, `budgets_profile.*`, `transactions_profile.*`, `phase4_financial_validation.*`, `phase5_cleaning_report.*`, `phase6_reconciliation.*`, `phase8_root_cause_report.md`, `phase8_root_cause_summary.json`, `join_feasibility.json`, `followup_checks.json`), and `D:\Myprojects\BDA495\logs\pipeline.log`.
