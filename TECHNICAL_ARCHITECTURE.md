# Technical Architecture: BDA-495 PySpark & Streamlit System

---

## 1. System Architecture Flow
```text
[Original CSVs (Read-Only)]
  Activity.csv (73.56 MB) ─┐
  Budgets.csv  (1.21 GiB) ─┼─> [PySpark CSV Reader: multiLine=false, column pruning]
  Transactions.csv (880MB)─┘          │
                                      ▼
                     [Phase 4: data_validation.py]
                                      │
                                      ▼
                     [Phase 5: data_cleaning.py]
                      ├──> processed/clean/    (activity, sectors, countries, budgets, transactions)
                      └──> processed/rejected/ (quarantined rows + rejection_reason)
                                      │
                                      ▼
                     [Phase 6: data_integration.py]
                      ├──> Pre-aggregated budget & tx tables at (id, currency, year)
                      ├──> integrated/activity_currency_year_fact & activity_currency_summary
                      └──> Automated source reconciliation (diff < 5e-5 across 16 currencies)
                                      │
                                      ▼
                     [Phase 7 & 8: Spark SQL Analytics]
                      ├──> budget_analysis.py       -> output/budget/
                      ├──> transaction_analysis.py  -> output/transactions/ & output/utilization/
                      └──> root_cause_analysis.py   -> output/root_cause/
                                      │
                                      ▼
                     [Phase 9: dashboard/app.py]
                      └──> Streamlit + Plotly (9 Tabs, 6 Sidebar Filters)
```

---

## 2. Memory & Performance Engineering (16 GB RAM Host)
- **Spark Configuration (`src/config.py`, `src/spark_session.py`)**:
  - `local[4]`, `spark.driver.memory = 6g`, `spark.driver.maxResultSize = 1g`, `spark.sql.shuffle.partitions = 16`, `spark.sql.adaptive.enabled = true`.
- **Column Pruning**: Immediately selects `26 / 305` (Activity), `11 / 267` (Budgets), and `25 / 298` (Transactions) columns on read, avoiding wide-table memory bloat and Catalyst/Janino 64 KB codegen limits.
- **Parallel CSV Parsing**: Verified `multiLine=false` yields identical row counts (`8,303`, `63,169`, `60,772`) while parallelizing `Budgets.csv` and `Transactions.csv` across `7–10` partitions instead of a single-thread bottleneck.
- **Windows-Safe Distributed Parquet I/O**:
  - Because `winutils.exe` and `hadoop.dll` are absent on the host Windows environment, `write_parquet()` streams Arrow record batches per Spark partition (`df.mapInArrow` + Snappy PyArrow `ParquetWriter`) without collecting DataFrames to the driver, and `read_parquet()` passes explicit `.parquet` file paths to `spark.read.parquet(*files)` to bypass `RawLocalFileSystem.listStatus()` native calls.

---

## 3. Module Inventory
| File | Responsibility |
|---|---|
| `src/config.py` | Centralized paths, Spark parameters, IATI codelists, pruned column lists |
| `src/spark_session.py` | Windows `JAVA_HOME` setup, `SparkSession` factory, logging, Arrow Parquet I/O |
| `src/data_validation.py` | Phase 4 financial, date, currency, type, and overlap checks |
| `src/data_cleaning.py` | Phase 5 standardization, deduplication, weight normalization, quarantine |
| `src/data_integration.py` | Phase 6 anti-fanout integration and source reconciliation |
| `src/budget_analysis.py` | Phase 7A Spark SQL allocation breakdowns |
| `src/transaction_analysis.py` | Phase 7B/C/D disbursement, utilization/gap, and outlier detection |
| `src/root_cause_analysis.py` | Phase 8 evidence tables and root-cause narrative generation |
| `src/main.py` | End-to-end orchestrator (`python -m src.main`) |
| `dashboard/app.py` | Interactive 9-tab Streamlit + Plotly dashboard |
