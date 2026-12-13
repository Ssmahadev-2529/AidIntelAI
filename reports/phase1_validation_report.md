# BDA-495 – Phase 1 Dataset Inspection & Validation Report

**Project**: PySpark-Based Root-Cause Analysis of Development Aid Flows (Theme: Governance)  
**Inspection Date**: 2026-12-11  
**Engine**: Apache PySpark 4.3.0 (Python 3.12.16, Java 17, `local[4]`, 6 GB driver memory)  
**Workspace Location**: `D:\Myprojects\BDA495` *(Note: `D:\BDA495` does not exist on disk; all three datasets reside in `D:\Myprojects\BDA495`.)*

---

## 1. Dataset Inventory & File Statistics

All three original CSV files were verified intact without modification:

| Dataset | File Path | Size (Bytes) | Size (MB / GB) | Format & Delimiter | Encoding | Line Endings | Total Rows | Total Columns | Corrupt CSV Rows |
|---|---|---:|---:|---|---|---|---:|---:|---:|
| **Activity** | `D:\Myprojects\BDA495\Activity.csv` | 77,130,294 | 73.56 MB (0.0718 GB) | RFC 4180 CSV, `,` delimiter, `"` quote/escape | UTF-8 (no BOM) | LF (`\n`) | **8,303** | **305** | 0 |
| **Budgets** | `D:\Myprojects\BDA495\Budgets.csv` | 1,294,652,371 | 1,234.68 MB (1.2057 GB)* | RFC 4180 CSV, `,` delimiter, `"` quote/escape | UTF-8 (no BOM) | LF (`\n`) | **63,169** | **267** | 0 |
| **Transactions** | `D:\Myprojects\BDA495\Transactions.csv` | 922,823,608 | 880.07 MB (0.8594 GB) | RFC 4180 CSV, `,` delimiter, `"` quote/escape | UTF-8 (no BOM) | LF (`\n`) | **60,772** | **298** | 0 |

*\*Note: `Budgets.csv` on disk is **1.21 GiB** (1.29 GB), smaller than the ~5 GB mentioned in the brief, yet averages ~20.5 KB per row because each normalized budget line repeats 260+ wide activity-level metadata/narrative columns.*

**Per-dataset full column & schema profiles** (with all 305 / 267 / 298 columns, PySpark inferred types, missing counts, and sample records):
- [activity_profile.md](file:///D:/Myprojects/BDA495/reports/activity_profile.md) ([activity_profile.json](file:///D:/Myprojects/BDA495/reports/activity_profile.json))
- [budgets_profile.md](file:///D:/Myprojects/BDA495/reports/budgets_profile.md) ([budgets_profile.json](file:///D:/Myprojects/BDA495/reports/budgets_profile.json))
- [transactions_profile.md](file:///D:/Myprojects/BDA495/reports/transactions_profile.md) ([transactions_profile.json](file:///D:/Myprojects/BDA495/reports/transactions_profile.json))

### Structural Design of the Three IATI Datastore Exports
1. **`Activity.csv` (Activity-level wide table, 305 cols)**: One row per activity snapshot, where multi-valued IATI elements (sectors, dates, participating orgs, embedded budgets, embedded transactions) are serialized as comma-separated strings within single CSV cells (internal narrative commas escaped as `\,`).
2. **`Budgets.csv` (Budget-line grain, 267 cols)**: Normalized to one row per budget period (`budget_type`, `budget_status`, `budget_period_start_iso_date`, `budget_period_end_iso_date`, `budget_value` are strictly scalar), while repeating activity-level columns and omitting `transaction_*` columns.
3. **`Transactions.csv` (Transaction-line grain, 298 cols)**: Normalized to one row per transaction (`transaction_*` fields are strictly scalar), while repeating activity-level columns and omitting `budget_*` columns.

---

## 2. Important Column Mapping (Phase 2)

### A. Activity Dataset (`Activity.csv`, 305 columns)
| Target Concept | Actual CSV Column(s) | Inferred Type | Missing Count (%) | Notes |
|---|---|---|---:|---|
| Activity identifier | `iati_identifier` | `string` | 0 (0.00%) | Primary join key; 8,215 distinct across 8,303 rows |
| Activity title | `title_narrative` | `string` | 0 (0.00%) | Narrative text |
| Reporting organization | `reporting_org_ref`, `reporting_org_type`, `reporting_org_narrative` | `string`, `int`, `string` | 0 (0.00%) | Donor / publisher identifier & name |
| Recipient country | `recipient_country_code`, `recipient_country_percentage`, `recipient_country_narrative` | `string` | `code`: 0 (0.00%); `pct`: 3,356 (40.42%) | All 8,303 rows contain `IN` (7,642 `IN` only; 661 multi-country e.g. `KE,NG,IN`) |
| Recipient region | `recipient_region_code`, `recipient_region_percentage` | `string` | 6,915 (83.28%) | Supplementary regional tags |
| Sector | `sector_vocabulary`, `sector_code`, `sector_percentage`, `sector_narrative` | `string` | `code`: 348 (4.19%); `vocab`: 665 (8.01%); `pct`: 3,216 (38.73%) | Comma-separated arrays mixing multiple vocabularies (`1`=DAC, `98`, `99`) |
| Activity status | `activity_status_code` | `int` | 0 (0.00%) | Codes: `2`=2,692; `3`=2,316; `4`=2,270; `1`=1,018; `5`=6; `6`=1 |
| Start / End date | `activity_date_type`, `activity_date_iso_date` | `string` | 0 (0.00%) | Positional arrays (`1`=Planned Start, `2`=Actual Start, `3`=Planned End, `4`=Actual End); 0 length mismatches |
| Default currency | `default_currency` | `string` | 133 (1.60%) | 11 currencies (`USD`=5,295, `EUR`=1,320, `GBP`=797, etc.) |
| Budget not provided flag | `budget_not_provided` | `int` | 8,294 (99.89%) | Rarely populated even when budgets are absent |

### B. Budget Dataset (`Budgets.csv`, 267 columns)
| Target Concept | Actual CSV Column(s) | Inferred Type | Missing Count (%) | Notes |
|---|---|---|---:|---|
| Activity identifier | `iati_identifier` | `string` | 0 (0.00%) | 4,754 distinct IDs across 63,169 rows |
| Budget type | `budget_type` | `int` | 721 (1.14%) | `2` (Revised)=32,251; `1` (Original)=30,197; `<NULL>`=721 |
| Budget status | `budget_status` | `int` | 3,513 (5.56%) | `1` (Indicative)=54,277; `2` (Committed)=5,379; `<NULL>`=3,513 |
| Budget period start | `budget_period_start_iso_date` | `timestamp` | 0 (0.00%) | ISO-8601 datetime (`yyyy-MM-dd'T'HH:mm:ss'Z'`); range `1900-01-01` to `9999-12-31` |
| Budget period end | `budget_period_end_iso_date` | `timestamp` | 0 (0.00%) | ISO-8601 datetime; range `1900-01-01` to `2055-01-01` |
| Budget amount | `budget_value` | `double` | 0 (0.00%) | Strictly scalar numeric (0 non-numeric, 0 comma-separated) |
| Currency | `budget_value_currency`, `default_currency` | `string` | `val_curr`: 1,836 (2.91%); `def_curr`: 577 (0.91%) | `coalesce(budget_value_currency, default_currency)` resolves **100%** (0 missing) |

### C. Transaction Dataset (`Transactions.csv`, 298 columns)
| Target Concept | Actual CSV Column(s) | Inferred Type | Missing Count (%) | Notes |
|---|---|---|---:|---|
| Activity identifier | `iati_identifier` | `string` | 0 (0.00%) | 8,176 distinct IDs across 60,772 rows |
| Transaction reference | `transaction_ref` | `string` | 44,764 (73.66%) | Often null; limits ref-based deduplication |
| Transaction type | `transaction_transaction_type_code` | `int` | 0 (0.00%) | **100% of rows (60,772 / 60,772) have code `3` (Disbursement)** |
| Transaction date | `transaction_transaction_date_iso_date` | `timestamp` | 0 (0.00%) | Range `2015-01-01` to `2026-12-08` (0 invalid) |
| Transaction amount | `transaction_value` | `double` | 0 (0.00%) | Strictly scalar numeric (0 non-numeric, 0 comma-separated) |
| Currency | `transaction_value_currency`, `default_currency` | `string` | `val_curr`: 27,704 (45.59%); `def_curr`: 563 (0.93%) | `coalesce(transaction_value_currency, default_currency)` resolves **100%** (0 missing) |
| Provider organization | `transaction_provider_org_ref`, `transaction_provider_org_narrative` | `string` | `ref`: 17,334 (28.52%); `name`: 18,871 (31.05%) | Note: `reporting_org_*` is 0% missing |
| Receiver organization | `transaction_receiver_org_ref`, `transaction_receiver_org_narrative` | `string` | `ref`: 41,088 (67.61%); `name`: 10,129 (16.67%) | Implementing / recipient entity |
| Tx-level country / sector | `transaction_recipient_country_code`, `transaction_sector_code` | `string` | `country`: 60,756 (99.97%); `sector`: 60,386 (99.36%) | Must fall back to Activity-level country/sector |

---

## 3. Data Quality Findings

### A. Duplicate Records & Identifier Uniqueness
1. **`Activity.csv` duplicate `iati_identifier`s (CRITICAL)**:
   - **8,303 rows** vs **8,215 distinct `iati_identifier`s** → **66 identifiers** appear 2–4 times (88 extra rows).
   - Only **3 exact full-row duplicate groups** (3 extra rows) exist; the remaining duplicate IDs represent **historical update snapshots** of the same activity (e.g., `CH-4-2008004751` appears 4 times with `last_updated_datetime` in 2018, 2019, 2020, and 2021).
   - **Embedded UTF-8 BOM anomaly**: Some duplicate `Activity.csv` rows contain a literal `\ufeff` character prefixed inside `reporting_org_ref` (e.g., `"\ufeffCH-4"`).
2. **`Budgets.csv` duplicates**:
   - **22 exact full-row duplicate groups** (22 extra rows across all 267 columns).
   - **101 key-level duplicate groups** (101 extra rows sharing identical `iati_identifier`, `budget_type`, `budget_status`, `budget_period_start_iso_date`, `budget_period_end_iso_date`, `budget_value`, `effective_currency`).
3. **`Transactions.csv` duplicates**:
   - **654 exact full-row duplicate groups** (**819 extra rows** across all 298 columns).
   - **875 key-level duplicate groups** (1,107 extra rows sharing `iati_identifier`, `transaction_ref`, `type`, `date`, `value`, `currency`, `provider_ref`, `receiver_ref`). *Note: Because `transaction_ref` is missing in 73.66% of rows, exact full-row duplicates (819 rows) are clearly redundant, whereas same-day identical-amount rows without `transaction_ref` require careful inspection before removal.*

### B. Financial Value & Period Anomalies
- **`Budgets.csv` (63,169 rows)**:
  - **Zero values**: **28,634 rows (45.33%)** have `budget_value == 0.0`.
  - **Negative values**: **540 rows (0.85%)** have `budget_value < 0.0`.
  - **Positive values**: **33,995 rows (53.82%)** have `budget_value > 0.0`.
  - **Invalid date intervals**: **51 rows** have `budget_period_end_iso_date < budget_period_start_iso_date`.
  - **Sentinel / extreme dates**: **38 rows** have `start_year = 1900` (`1900-01-01`), **1 row** has `start_year = 9999` (`9999-12-31`), and future budgets extend through **2055**.
  - **Mixed period granularities**: Monthly `<=35d` (43,397), Quarterly `36–100d` (10,686), Annual `201–370d` (8,298), Multi-year `>370d` (556), Half-year `101–200d` (181), Negative `<0d` (51).
  - **Original vs. Revised overlap**: `budget_type = 1` (Original, 30,197 rows) and `budget_type = 2` (Revised, 32,251 rows) coexist. Summing both without precedence rules double-counts budgets.
- **`Transactions.csv` (60,772 rows)**:
  - **Zero values**: **14,243 rows (23.44%)** have `transaction_value == 0.0`.
  - **Negative values**: **2,096 rows (3.45%)** have `transaction_value < 0.0` (accounting reversals / adjustments).
  - **Positive values**: **44,433 rows (73.11%)** have `transaction_value > 0.0`.
  - **Single transaction type**: Every row (`60,772`) has `transaction_transaction_type_code = '3'` (Disbursement). Other IATI types (commitments `2`, expenditures `4`, interest `5`) appear only inside `Activity.csv`'s serialized array columns, not in `Transactions.csv`.

### C. Currencies (No Single Currency!)
- **`Budgets.csv` (11 effective currencies)**: `USD` (54,572 rows / 134.81B), `GBP` (4,297 / 2.43B), `EUR` (3,051 / 11.98B), `CAD` (786 / 2.34B), `DKK` (200 / 100.0M), `NOK` (200 / 546.3M), `INR` (24 / 1.21B), `AUD` (17 / 19.4M), `KRW` (10 / 1.64B), `SEK` (8 / 34.4M), `PKR` (4 / 797K).
- **`Transactions.csv` (15 effective currencies)**: `USD` (32,918 rows / 75.49B), `GBP` (19,055 / 1.23B), `EUR` (3,329 / 7.58B), `DKK` (1,857 / 2.07B), `INR` (1,672 / 12.03B), `CAD` (809 / 2.18B), `NOK` (352 / 498.0M), `CHF` (325 / 49.8M), `XDR` (287 / 201.8M), `AUD` (139 / 70.6M), `KRW` (10 / 904.1M), `NGN` (9 / 49.9M), `SEK` (8 / 2.53M), `VND` (1 / 107.8M), `IDR` (1 / 220.4M).
- **Important**: Raw sums above are *nominal sums in native currencies* (and in `Budgets.csv` include both `budget_type` 1 and 2). They must NEVER be summed across currencies without explicit FX conversion or currency-stratified reporting.

---

## 4. Common Identifiers & Join Feasibility (Phase 3 Assessment)

Join key across all three files: `trim(iati_identifier)` (0 nulls in all three files).

| Metric | Count | Coverage % |
|---|---:|---:|
| Total distinct `iati_identifier` across all 3 files | **8,215** | 100.00% |
| Distinct IDs in `Activity.csv` | **8,215** | 100.00% of union |
| Distinct IDs in `Budgets.csv` | **4,754** | 57.87% of Activities |
| Distinct IDs in `Transactions.csv` | **8,176** | 99.53% of Activities |
| IDs in **all three** (`Activity ∩ Budgets ∩ Transactions`) | **4,747** | 57.78% of Activities |
| `Budgets` IDs matched in `Activity` | **4,754 / 4,754** | **100.00%** (0 orphan Budget IDs) |
| `Transactions` IDs matched in `Activity` | **8,176 / 8,176** | **100.00%** (0 orphan Tx IDs) |
| `Activity` IDs with **Transactions only** (NO Budgets) | **3,429** | 41.74% of Activities |
| `Activity` IDs with **Budgets only** (NO Transactions) | **7** | 0.09% of Activities |
| `Activity` IDs with **neither** Budgets nor Transactions | **32** | 0.39% of Activities |

### Cardinality & Double-Counting Hazards
1. **Activity ↔ Budgets**: **1 : Many** (after deduplicating `Activity.csv` from 8,303 to 8,215 rows). Budgets have 1 to 314 rows per activity (median 3, p95 38, avg 13.29).
2. **Activity ↔ Transactions**: **1 : Many** (after deduplicating `Activity.csv`). Transactions have 1 to 2,454 rows per activity (median 1, p95 32, avg 7.43).
3. **Budgets ↔ Transactions (Many : Many Trap)**: Joining `Budgets.csv` directly to `Transactions.csv` on `iati_identifier` would produce **1,224,384 rows** (e.g., `GB-CHC-207544-61007`: 7 × 2,454 = **17,178 rows** for 1 activity; `44000-P121731`: 262 × 62 = **16,244 rows**), causing severe financial double-counting.
4. **Correct Integration Pattern**: Aggregate `Budgets` and `Transactions` **independently** to `(iati_identifier, currency, year)` or `iati_identifier` grain *before* joining to deduplicated `Activity` metadata.

---

## 5. Financial Analysis Feasibility

| Analytical Question | Feasibility | Key Constraints / Guardrails Required |
|---|---|---|
| **Allocation & Budget Analysis** | **Feasible (with caveats)** | Covers 4,754 of 8,215 activities (57.87%). Must resolve `budget_type` (1=Original vs 2=Revised) so periods aren't double-counted; must filter out/flag `budget_period_end < start` (51 rows) and sentinel years (`1900`, `9999`). |
| **Disbursement & Transaction Analysis** | **Highly Feasible** | Covers 8,176 of 8,215 activities (99.53%). All 60,772 rows in `Transactions.csv` are Type `3` (Disbursement) spanning `2015–2026`. Country/sector attribution must fall back to Activity-level columns (~99.4–99.97% null at tx level). |
| **Budget vs. Disbursement & Gap Analysis** | **Feasible ONLY on Aligned Scope** | Must restrict direct Gap (`Budget - Disbursement`) and Utilization (`Disbursement / Budget * 100`) to: (1) the **4,747** activities present in both datasets, (2) **compatible time window (`2015–2026`)**, because `Budgets.csv` includes `2004–2014` and `2027–2055` while `Transactions.csv` only covers `2015–2026`, and (3) **compatible currency** (same native currency or explicitly documented FX conversion). Flows for the 3,429 unbudgeted activities (e.g., 1,859 GlobalGiving, 395 ADB, 334 Irish Aid) must be reported separately, not as negative gaps. |
| **Multi-country & Multi-sector Attribution** | **Feasible with Weighting** | All 8,303 activities include `IN` (India); 661 are multi-country. Multi-country sums must weight by `recipient_country_percentage` (or distinguish India-only vs multi-country). Sector analysis must filter to a single `sector_vocabulary` (e.g., `'1'` = OECD DAC CRS 5-digit) and weight by `sector_percentage` to prevent cross-vocabulary double counting. |

---

## 6. Potential Technical Problems Observed

1. **Windows `JAVA_HOME` & `HADOOP_HOME` Environment Mismatch**:
   - System `JAVA_HOME` points to a non-existent `jdk-17.0.21.1-hotspot` path, whereas the installed JDK is `C:\Program Files\Eclipse Adoptium\jdk-17.0.21.10002-hotspot`. `spark_session.py` must set `JAVA_HOME` explicitly.
   - System `HADOOP_HOME` (`D:\Hadoop\hadoop-3.5.0`) has no binaries (`winutils.exe` missing). CSV reads succeed without it, but Parquet writes in Phase 5 on Windows may require a valid `winutils.exe` / `hadoop.dll` or Spark local-FS configuration verification.
2. **PySpark 4.3.0 vs. Pandas 3.1.2 Warning**:
   - PySpark 4.3.0 emits a `FutureWarning` that `pandas >= 3.0.0` is not yet fully supported. `requirements.txt` should pin `pandas<3.0.0` (e.g., `pandas>=2.2,<3.0`) for safe Spark/Streamlit interoperability.
3. **`multiLine=true` Single-Partition CSV Bottleneck**:
   - Using `.option("multiLine", "true")` forced Spark into 1 partition, making 1.29 GB `Budgets.csv` take 224s for repeated scans. Follow-up verification proved `.option("multiLine", "false")` produces identical row counts (`8,303`, `63,169`, `60,772`) while parallelizing across 7–10 partitions (~2–3s per scan).
4. **Wide Schema (267–305 columns) Catalyst/Janino Limit**:
   - Full-width aggregations across 300+ columns must use column pruning (selecting only needed columns) or chunked expressions to stay below Janino's 64 KB generated bytecode method limit and stay well within 16 GB RAM.
5. **Currency Normalization**:
   - 16 distinct ISO/IMF currency codes appear across Budgets and Transactions (including `XDR`), with no FX rate column in the CSVs. Any cross-currency aggregation requires either currency-stratified metrics or an explicit, documented reference FX rate table.

---

## 7. Recommended Next Steps (Awaiting User Approval)

Once approved, proceed sequentially through Phases 4–9 inside `D:\Myprojects\BDA495`:
1. **Scaffold project structure** (`src/`, `processed/`, `output/`, `logs/`, `dashboard/`, `requirements.txt`, `README.md`) and verify Windows Parquet write support.
2. **Phase 4 & 5 (`data_validation.py`, `data_cleaning.py`)**:
   - Deduplicate `Activity.csv` (8,303 → 8,215 unique `iati_identifier`s keeping latest `last_updated_datetime`, stripping `\ufeff` BOMs).
   - Parse & normalize `activity_date_iso_date` (start/end dates) and `sector_vocabulary == '1'` + `recipient_country_percentage`.
   - Clean `Budgets.csv` and `Transactions.csv`, resolve effective currencies (`coalesce`), route invalid/negative/zero/out-of-range-date/duplicate rows to quarantine Parquet tables with explicit rejection reasons, and persist clean Parquet datasets under `D:\Myprojects\BDA495\processed\`.
3. **Phase 6 (`data_integration.py`)**:
   - Build separate pre-aggregated Budget (handling Original vs Revised precedence) and Disbursement fact tables at `(iati_identifier, currency, year)` grain, join cleanly to deduplicated Activity metadata, and reconcile 100% of totals against cleaned sources.
4. **Phase 7 & 8 (`budget_analysis.py`, `transaction_analysis.py`, `root_cause_analysis.py`)**:
   - Compute period-aligned (`2015–2026`) and currency-aware allocation, disbursement, utilization, gap, and root-cause diagnostics (project delays, budget revisions, unbudgeted donors, reporting-period mismatches).
5. **Phase 9 (`dashboard/app.py`)**:
   - Build the interactive Streamlit + Plotly dashboard reading strictly from `D:\Myprojects\BDA495\processed\` and `output/`.
