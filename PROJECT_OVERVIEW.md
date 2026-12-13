# Project Overview: BDA-495 – PySpark-Based Root-Cause Analysis of Development Aid Flows

**Project ID:** BDA-495  
**Theme:** Governance  
**Technology Stack:** Python 3.12.16, Apache PySpark 4.3.0, PyArrow, Streamlit 1.68.0, Plotly 7.2.0  
**Project Directory:** `D:\Myprojects\BDA495`

---

## 1. Problem Statement
International development aid flows involve billions of dollars across thousands of multi-year projects, multiple reporting organizations, overlapping sector classifications, and multiple currencies. Naive spreadsheet or direct SQL-join analysis of raw IATI (International Aid Transparency Initiative) exports produces severe distortions:
- **Cartesian fan-out** (`1.22 million` rows) if normalized budget lines are joined directly to normalized transaction lines.
- **Double counting** (`21,449` superseded Original budgets vs Revised budgets; multiple sector vocabularies summing >100%).
- **False funding gaps** caused by comparing `1900–2055` budgets against `2015–2026` disbursements, mixing `16` native currencies, or mixing budgeted projects with `3,429` unbudgeted projects.

## 2. Project Objectives
1. Inspect, validate, and clean three real-world IATI Datastore CSV datasets (`Activity.csv`, `Budgets.csv`, `Transactions.csv`) using memory-efficient PySpark on a 16 GB RAM workstation without altering the source files.
2. Build an anti-double-counting analytical data model in Parquet format with automated source reconciliation.
3. Quantify funding allocations, disbursements, comparable utilization percentages, funding gaps, and unusual financial patterns across countries, DAC sectors, donors, projects, and years.
4. Perform evidence-based root-cause analysis distinguishing confirmed reporting/structural facts from candidate operational explanations (without inferring fraud or corruption).
5. Deliver an interactive 9-tab Streamlit + Plotly dashboard backed strictly by processed Parquet/CSV outputs.

## 3. Key Verified Findings Snapshot
- **Scale Processed**: `8,303` Activity rows (`8,215` unique projects), `63,169` Budget rows (`62,465` clean; `41,016` effective), and `60,772` Transaction rows (`59,931` clean Disbursements).
- **100% Source Reconciliation**: Zero discrepancy (`max diff < 5e-05`) between cleaned source tables and integrated analytical tables across all `16` currencies.
- **Portfolio Highlights (2015–2026 Aligned Window)**:
  - **USD Comparable (`1,763` projects)**: Effective Budget = `USD 30.42B`, Net Disbursement = `USD 36.47B`, Utilization = `119.90%` (Gap = `USD -6.05B`), driven largely by World Bank downward budget revisions (`-55.55%` vs Original budgets).
  - **USD Unbudgeted Disbursements (`3,481` projects)**: `USD 39.02B` disbursed without matching period budgets (led by Asian Development Bank at `USD 30.81B`).
  - **EUR Comparable (`607` projects)**: Budget = `EUR 10.15B`, Disbursement = `EUR 6.73B`, Utilization = `66.30%` (Gap = `EUR 3.42B`).
  - **GBP Comparable (`783` projects)**: Budget = `GBP 1.75B`, Disbursement = `GBP 1.16B`, Utilization = `66.09%` (Gap = `GBP 595.04M`).
