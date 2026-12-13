# AIDINTEL / BDA-495 – Independent Technical & Problem-Solution Evaluation

**Location:** `D:\Myprojects\BDA495`  
**Evaluated Stack:** Apache PySpark (4.x), FastAPI, SQLAlchemy (SQLite/PostgreSQL), Scikit-learn, React/TypeScript/Tailwind, React Leaflet (`CARTO` / `OpenStreetMap`), Streamlit (preserved).

---

## Core Evidence Chain

> **WHAT IS THE PROBLEM?**  
> International development aid published under the IATI Datastore standard is fragmented across multi-gigabyte schemas with overlapping Original vs. Revised budgets, native currency fragmentation (`16` currencies), multi-year horizon mismatches (`1990–2054` budgets vs. `2015–2026` transactions), unbudgeted disbursement streams, negative accounting reversals, and multi-country grant pooling—causing naive spreadsheet/SQL joins to double-count allocations (`1.22M` Cartesian fan-out) or misstate utilization ratios.
>
> **WHY DOES IT OCCUR?**  
> IATI reporting mixes two distinct financial feeds (`Budgets.csv` forward schedules vs. `Transactions.csv` cash disbursements), allows optional `<budget>` omissions (`3,481` unbudgeted USD activities), revises baselines downward (`-55.55%` across `238` paired USD activities), and encodes multi-country/multi-sector shares in unnormalized percentage arrays.
>
> **WHAT DOES THE DATA PROVE?**  
> Tracing the actual IATI CSVs (`Activity.csv` 77.1 MB / 8,303 rows; `Budgets.csv` 1.29 GB / 63,169 rows; `Transactions.csv` 922.8 MB / 60,772 rows) proves:
> - Total USD comparable utilization (`2015–2026`) is `119.90%` (`$30.42B` budget vs `$36.47B` disbursement across `1,763` activities), **distinct from** `$39.02B` in unbudgeted USD disbursements across `3,481` activities (led by Asian Development Bank at `$30.81B`).
> - `36.53%` of effective USD budgets fall outside `2015–2026` (`$17.51B` pre-2015 & post-2026), explaining apparent "unspent" gaps if time boundaries are ignored.
> - Multi-country regional grants allocate an average `23.26%` share to India across `256` comparable USD activities; unweighted sums distort country exposure by ~4× on those grants (`$887.2M` gross vs `$199.4M` India-weighted).
> - Public Administration (`12110`) carries a `$124.95M` comparable gap (`93.13%` utilization), whereas Urban Infrastructure (`21023`) shows `$9.16B` total weighted disbursement driven largely by unbudgeted flows (`-$865.95M` comparable gap at `169.33%` comparable utilization).
>
> **HOW DOES AIDINTEL SOLVE IT?**  
> 1. **PySpark Anti-Fanout ETL (`src/`)**: Deduplicates activities (`8,303 → 8,215`), suppresses `21,449` superseded Original budgets, aggregates budgets/transactions independently to `(activity, currency, year)`, weights country/sector percentages cleanly (conservation error `≤ $0.03` across `$75.49B`), and quarantines invalid rows (`raw = clean + rejected`).  
> 2. **Multi-Currency Isolation + Historical WDI FX**: Preserves 16 isolated native currencies and applies verifiable World Bank WDI `PA.NUS.FCRF` annual averages without ever inventing missing rates (`XDR`, `2026` remain explicitly isolated).  
> 3. **Evidence-Based Root-Cause & Leak-Free ML**: Separates 7 empirical variance factors from unproven causal claims, detects statistical outliers (`IsolationForest`, `263 / 5,246` USD), and forecasts active cohort run-rate using an unbiased complete transition panel (`n = 3,090` holdout transitions).  
> 4. **Zero-Key Full-Stack Intelligence**: Serves precomputed Parquet analytics in milliseconds via FastAPI RBAC REST APIs, CSV/Excel/PDF exports, and a 12-page React UI with React Leaflet (`CARTO` + `OpenStreetMap`, zero paid API keys).
>
> **HOW DO WE VERIFY THE SOLUTION?**  
> Independent SQL/Python conservation math, reconciliation assertions (`test_api.py`), provenance & missing-rate FX tests (`test_fx.py`), unbiased chronological holdout ML benchmarking (`test_ml.py`), RBAC & export validation (`test_security_and_exports.py`), non-destructive ingestion CDC (`test_ingestion.py`), `Vitest` UI tests (`6/6`), `Playwright` headless Chromium E2E (`test_e2e_playwright.py`), and `Streamlit AppTest` (`9` tabs).

---

## Phase 8: Problem Investigation & Phase 9 Resolution Matrix

| ID | Identified Problem | Root Cause | Impact | Severity | Status After Phase 9 |
|---|---|---|---|---|---|
| **P01** | ML forecasting dropped `47.5%` (`3,532 / 7,440`) of active USD transitions via `next_year == year + 1` inner logic, causing `$11.00B` runaway 2028 forecast | Survivorship bias: zero-disbursement years (`t+1` absent from `fact_cy`) were excluded instead of receiving `0.0` target | Over-predicted 2028 run-rate; biased test metrics | **Critical** | **RESOLVED** — Complete unbiased transition panel (`4,350` train / `3,090` test) cut USD HGBR RMSE `$21.85M → $16.91M` & MAE `$7.56M → $4.65M` (`R² 0.1766`), bringing 2026–2028 estimates to `$4.82B / $4.58B / $5.25B` |
| **P02** | `get_sectors` & `SectorIntelligencePage` omitted comparable sector funding gaps & utilization %, and ignored top-bar `sector` filter | Merged only `f_yr_act` without `comp_df`; passed `None` for `sector` | Couldn't separate unbudgeted flows from comparable sector gaps | **High** | **RESOLVED** — Joined `comp_df` in `get_sectors`, added `comparable_funding_gap` & `utilization_pct` schema/columns + Sector Funding Gaps chart, wired `sector` query param |
| **P03** | Filtering by a partner country (e.g. `country=US`) showed `$19,999` gross pool on `GlobalMapPage` Gaps KPIs directly under `$6,899.66` weighted US share | `_filter_activity_slice` filters by `iati_identifier.isin(...)` without country-weighting multi-country grants | Could confuse co-recipient share vs total grant pool on drill-down | **High** | **PARTIALLY RESOLVED** — Added explicit co-recipient clarity banner on `GlobalMapPage.tsx` comparing weighted share vs unweighted pool; full weighted KPI recomputation remains API slice scope |
| **P04** | Incremental CSV ingestion stages snapshots (`ingestion_snapshots/`) without updating live `DataStore` or auto-running Spark | `pipeline.py` isolates staging to avoid mutating verified Parquet mid-request | New staged batches aren't immediately visible in charts until Spark re-runs | **High** | **PARTIALLY RESOLVED** — Added explicit `requires_pipeline_reprocess: true` API response flag & note (`python -m src.main`) |
| **P05** | `USD Historical FX View` (`get_converted_usd_summary`) ignored `country`, `sector`, `donor`, & `search` sidebar filters | Endpoint accepted only `year_start` and `year_end` | Converted FX table stayed global while top KPIs filtered down | **Medium** | **RESOLVED** — Added full entity filtering across `fx_service.py`, `routes_fx.py`, `api.ts`, and `ExecutiveOverviewPage.tsx` |
| **P06** | PostgreSQL 16 container & `docker compose` runtime unverified locally | Host lacks `docker` and `psql` binaries | Verified ORM & `001_initial_schema.sql` only on local SQLite (`aidintel_meta.db`) | **Medium** | **BLOCKED (Host Env)** — Verified schema/configs in place; live container boot requires Docker host |
| **P07** | Root-Cause Explorer updates dynamically by `currency` only, not arbitrary `year`/`country` cuts | Precomputed PySpark `rc_*` summary tables are grouped by `currency` | Expected scope, but UI could mislead if unlabelled | **Low** | **RESOLVED (Clarified)** — Added explicit cohort-scope notice on `RootCauseExplorerPage.tsx` |

---

## Phase 10: Final Acceptance Checklist

| Component / Requirement | Status | Evidence |
|---|---|---|
| Frontend React + Vite + Tailwind + 12 Pages | **PASS** | `npm run build` exit `0`; `Vitest` **6/6**; live `Playwright` across all 12 pages (`0` errors) |
| Zero-Key Leaflet Global Map (`185` country coords) | **PASS** | CARTO + OpenStreetMap tiles; `0` Google Maps deps (`GMAP_SOURCE_HITS=0`); donor/sector/gap drill-downs verified |
| FastAPI Backend, RBAC, Swagger, & CSV/XLSX/PDF Exports | **PASS** | `tests/test_api.py` (14/14) & `tests/test_security_and_exports.py` (2/2) passed |
| PySpark Pipeline & Financial Reconciliation Preserved | **PASS** | Conservation error `≤ $0.03` across Countries/Sectors/Donors (`$30.42B` budget, `$75.49B` disb.) |
| Multi-Currency Isolation & Historical WDI FX | **PASS** | `16` isolated currencies + `PA.NUS.FCRF` FX verified in `test_fx.py` (`XDR`/`2026` kept unconverted) |
| ML Anomaly Detection & Unbiased Chronological Forecasting | **PASS** | Unbiased `n = 3,090` holdout passed (`test_ml.py` 3/3); HGBR RMSE `$16.91M` beats Zero & Naive baselines |
| Preserved Streamlit 9-Tab Dashboard | **PASS** | `AppTest.from_file('dashboard/app.py').run()` passed (`STREAMLIT_TABS=9`, 0 exceptions) |
| PostgreSQL 16 & Docker Compose Live Execution | **BLOCKED** | Implemented & documented; execution blocked locally (`docker` and `psql` absent from host PATH) |
| Live Incremental Spark Re-Execution After CSV Stage | **NOT IMPLEMENTED** | Ingestion stages validated diffs non-destructively; requires manual `python -m src.main` re-run |

---

## Improvement Roadmap

1. **Critical Fixes (Done / Immediate Next)**:
   - *(Done)* Eliminated ML panel survivorship bias (`P01`), added Sector comparable gaps (`P02`), filtered FX endpoint (`P05`).
   - Run `docker compose up --build` on a Docker-enabled host to validate PostgreSQL 16 live migration & container healthchecks (`P06`, *Low complexity*).
2. **Important Improvements**:
   - Add an optional `weighted_by_country=true` mode in `_filter_activity_slice` so country-filtered KPIs reflect percentage-weighted co-recipient shares directly (`P03`, *Medium complexity*).
   - Add an admin-triggered async background job (`subprocess` / Celery / worker queue) running `src.main` to promote staged `ingestion_snapshots/` into `processed/` cleanly (`P04`, *Medium complexity*).
3. **Advanced Features**:
   - Incorporate `Budgets.csv` / `Transactions.csv` sub-annual (monthly/quarterly) disbursement seasonality and direct multi-horizon models (`h = 1, 2, 3`) for project completion curves (*Medium-High complexity*).
   - Add automated IMF SDR (`XDR`) & ECB `2026` daily FX sync alongside WDI annual series (*Low-Medium complexity*).
4. **Future Research Opportunities**:
   - Combine IATI `<description>` / transaction narrative NLP embeddings with disbursement timing to classify structural causes of delay (procurement vs. regulatory vs. macro-fiscal shifts) (*High complexity*).
