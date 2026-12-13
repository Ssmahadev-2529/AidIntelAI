# Presentation Guide: College Review & Live Demonstration Script

**Estimated Demo Time:** 8–10 minutes

---

## 1. Pre-Demo Checklist (30 Seconds Before Presenting)
1. Ensure original CSVs are present in `D:\Myprojects\BDA495\`.
2. Start the Streamlit dashboard from PowerShell:
   ```powershell
   cd D:\Myprojects\BDA495
   C:\Users\ssmah\.venvs\bda495\Scripts\streamlit.exe run dashboard\app.py
   ```
3. Open `http://localhost:8501` in the browser and verify `USD`, `2015–2026` loads cleanly (`Filtered Activities: 5,245`).

---

## 2. Suggested Slide / Demo Walkthrough

### Step 1: Problem & Big Data Engineering (2 mins)
- Show [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) and [TECHNICAL_ARCHITECTURE.md](TECHNICAL_ARCHITECTURE.md).
- Highlight **why naive tools fail**:
  - `Budgets.csv` (`1.21 GiB`, `267` cols) and `Transactions.csv` (`880 MB`, `298` cols) repeat wide activity narratives on every line.
  - Joining Budgets directly to Transactions would cause a **`1.22M`-row Cartesian explosion**.
  - PySpark (`local[4]`, `6 GB` driver, column pruning, Arrow-backed Parquet I/O) cleans, deduplicates, and reconciles all data with `< 5e-05` numeric diff.

### Step 2: Dashboard Live Demo — Tab-by-Tab Flow (5 mins)
1. **Tab 1 (`1. Executive Summary`)**:
   - Point out the 5 KPIs (`USD 30.42B` Comparable Budget, `USD 75.49B` Total Net Disbursements, `USD -6.05B` Comparable Gap, `119.90%` Utilization).
   - Explain the **Scope & Reversal Summary** banner: why `USD 39.02B` (`3,481` unbudgeted/zero-budget activities) is kept separate from the `USD 36.47B` (`1,763` comparable activities) utilization calculation.
   - Switch **Currency** dropdown from `USD` → `EUR` (`66.30%` utilization, `EUR 3.42B` gap) → back to `USD`, emphasizing that **16 native currencies are never blindly mixed**.
2. **Tab 2 (`2. Country-wise Funding`) & Tab 3 (`3. Sector-wise Funding`)**:
   - Show India (`IN`) dominance vs. multi-country weighted allocations, and explain how filtering `sector_vocabulary = '1'` prevents cross-vocabulary triple-counting.
3. **Tab 4 (`4. Donor Contributions`) & Tab 5 (`5. Budget vs Disbursement`)**:
   - Contrast **World Bank** (budgeted + disbursed) vs **Asian Development Bank** (`USD 30.81B` disbursed with zero `Budgets.csv` lines).
   - Toggle the log-scale scatter in Tab 5 to show World Bank vs Gates Foundation vs UNICEF vs Global Fund.
4. **Tab 6 (`6. Funding Gap Analysis`) & Tab 7 (`7. Yearly Trends`)**:
   - Show the **2020 COVID-19 disbursement spike** (`USD 8.6B` net disbursements) and the **Original vs Revised Budget** comparison chart in Tab 7.
5. **Tab 8 (`8. Root-Cause Investigation`)**:
   - Walk through the 3 major quantified drivers: Unbudgeted Donor Flows (`USD 39.02B`), Downward Budget Revisions (`-55.55%`), and Reporting-Period Mismatch (`36.53%` outside `2015–2026`).
6. **Tab 9 (`9. Data Quality Report`)**:
   - Show exact row conservation (`Raw == Clean + Quarantined`), quarantine reasons, and the `PASSED` currency-by-currency reconciliation table.

---

## 3. Anticipated Q&A for Review Panel
- **Q: Why is USD Utilization `119.90%` (>100%)?**  
  *A:* On `238` USD projects with both Original and Revised budgets (`2015–2026`), Revised budgets dropped by `-55.55%` (`USD 50.41B → USD 22.41B`), while disbursements tracked closer to original commitments. In EUR (`66.30%`) and GBP (`66.09%`), where downward revisions didn't dominate, utilization is under `100%`.
- **Q: Does a funding gap or >100% utilization prove corruption?**  
  *A:* No. Our audit proves that reporting asymmetries (unbudgeted donors), budget revisions, lifecycle stages (Pipeline = `0.75%`), and horizon mismatches (`1900–2055` vs `2015–2026`) explain the major variances.
- **Q: Why not convert all 16 currencies to USD?**  
  *A:* Neither the IATI CSVs nor an offline static dataset include verified historical spot FX rates for all 16 currencies (including `XDR`); converting with guessed rates would fabricate financial figures.
