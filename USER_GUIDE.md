# AIDINTEL User Guide

## 1. Global Top Filter Bar
Every analytical page responds dynamically to the persistent top control strip:
- **Currency**: Selects native currency (`USD`, `EUR`, `GBP`, `CAD`, `INR`, etc.). Metrics remain strictly isolated by currency unless you toggle the **USD Historical FX View** on Executive Overview.
- **Years**: Adjusts budget and transaction window (`2015–2026` default comparable window). Selecting pre-2015 years disables comparable utilization KPIs to prevent period mismatch.
- **Country / Sector / Donor / Search**: Filters results in real time across charts, tables, and activity counts.
- **Sign In / Register**: Creates a `viewer` JWT session (or logs in `analyst`/`admin` users to enable incremental CSV ingestion staging).
- **Dark / Light Mode**: Toggles interface theme via the Sun/Moon icon.

## 2. Navigating the 12 Pages
1. **Executive Overview**: Core KPI cards, yearly budget vs. disbursement trends, lifecycle breakdown, and toggle between **16 Native Currencies** and **USD Historical FX Equivalents** (`WDI PA.NUS.FCRF`).
2. **Global Funding Map**: Interactive React Leaflet bubble map showing percentage-weighted recipient aid across partner countries (click markers or codes to drill down).
3. **Country Intelligence**: Top recipient country chart and single-country vs. multi-country weighting impact table.
4. **Sector Intelligence**: OECD DAC sector allocation vs. disbursement rankings.
5. **Donor Intelligence**: Reporting organization contributions, reversals, and comparable utilization (click any donor to apply global filter).
6. **Budget vs Disbursement**: Original vs. Revised vs. Effective budgets, YoY net disbursement growth, and paginated record tables.
7. **Funding Gap Investigation**: Sort comparable activities by largest gap, under-disbursed, over-disbursed, or highest utilization, plus flagged unusual patterns.
8. **Root-Cause Explorer**: 7 empirical findings separating confirmed data facts from structural hypotheses and limitations.
9. **Predictive Intelligence**: Chronological `2016–2022` / `2023–2025` model benchmark, `2026–2028` disbursement estimates with `90%` intervals, and `IsolationForest` outlier tables.
10. **Data Quality & Transparency**: Inspects PySpark validation, quarantine counts, join feasibility, and reconciliation reports.
11. **Activity Explorer**: Search activities by cohort or keyword and click any row to inspect line-item counts and currency summaries.
12. **Reports & Downloads**: Export all 6 analytical reports as CSV, multi-sheet Excel (`.xlsx`), or PDF, and stage incremental IATI CSV batches (Analyst/Admin role required).
