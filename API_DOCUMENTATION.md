# AIDINTEL API Documentation

Interactive Swagger/OpenAPI UI is served automatically at `http://127.0.0.1:8000/docs` (schema at `/openapi.json`). All endpoints are prefixed with `/api`.

## Health & Metadata
- `GET /api/health` — Backend liveness and loaded dataset counts.
- `GET /api/currencies` — Utilization, comparable budgets, disbursements, gaps, and unbudgeted totals across all 16 native currencies.

## Core Financial Analytics
- `GET /api/overview?currency=USD&year_start=2015&year_end=2026&country=&sector=&donor=&search=` — Filtered KPI totals, lifecycle breakdown, and currency matrix.
- `GET /api/countries?...&page=1&page_size=200` — Country-wise percentage-weighted budgets, disbursements, and single vs. multi-country split breakdown.
- `GET /api/sectors?...&page=1&page_size=50` — Primary OECD DAC sector allocations and India-weighted shares.
- `GET /api/donors?...&page=1&page_size=50` — Reporting organization budgets, disbursements, reversals, and comparable utilization.
- `GET /api/budgets?...&page=1&page_size=50` — Activity-level Original, Revised, Effective, Pre-2015, and Post-2026 budgets.
- `GET /api/disbursements?...&page=1&page_size=50` — Gross disbursements, negative reversals, and net disbursements.
- `GET /api/funding-gaps?...&sort_by=abs_gap|positive_gap|negative_gap|utilization_desc&page=1&page_size=50` — Comparable `ALIGNED_COMPARABLE` gap investigation + unusual pattern alerts.
- `GET /api/yearly-trends?...` — Annual budget revisions, net disbursements, and YoY growth.
- `GET /api/root-causes?currency=USD` — 7 evidence-backed root-cause cards + diagnostic sub-tables.
- `GET /api/data-quality` — Validation, cleaning quarantine, reconciliation, and join feasibility summaries (`reports/*.json`).
- `GET /api/activities` & `GET /api/activities/{activity_id:path}` — Activity registry pagination and full detail inspection (supports `/` inside IATI IDs).

## Multi-Currency FX & Machine Learning
- `GET /api/fx/rates?currency=` — Verified World Bank WDI `PA.NUS.FCRF` annual historical FX rates.
- `GET /api/fx/converted-summary?year_start=2015&year_end=2026` — Converted USD subtotals alongside explicit unconverted native remainders.
- `GET /api/ml/anomalies?currency=USD&top_n=25` — `IsolationForest` outlier detection + per-activity `top_feature_drivers` (`robust_abs_z`) + unusual donor rollup.
- `GET /api/ml/forecast?currency=USD&horizon_years=3` — Chronological holdout evaluation vs. baselines + 2026–2028 estimates with 90% CI + `permutation_importance` (`relative_share_pct`).

## Security, Exports & Incremental Ingestion
- `POST /api/auth/register` — Register `viewer` (or privileged roles with `X-Bootstrap-Secret`).
- `POST /api/auth/login` — Obtain Bearer JWT (`200`) or reject invalid credentials (`401`).
- `GET /api/auth/me` — Authenticated user profile (`401` if missing token).
- `PATCH /api/auth/users/{username}/role` — Admin-only role promotion (`403` for non-admin).
- `GET /api/auth/audit-logs` — Admin/Analyst security audit log history.
- `GET /api/reports/catalog` & `GET /api/reports/export/{report_type}?format=csv|xlsx|pdf&currency=USD` — Downloadable reports for `countries`, `donors`, `sectors`, `utilization`, `root-causes`, `data-quality`.
- `GET /api/ingestion/history` & `POST /api/ingestion/stage-csv` — Incremental IATI CSV validation and SHA-256 diff staging (requires `analyst` or `admin` JWT).

## Development Need Intelligence & Allocation Mismatch Engine
- `GET /api/development/indicators?domain=` — World Bank WDI catalog, polarity, rationale, default weights, and country coverage.
- `GET /api/development/need-index?scope=multi_country_co_recipient|all_countries&weights=&directions=&min_indicators=4` — Configurable Development Need Index (`0–100`) with dynamic weight normalization and provenance.
- `GET /api/development/allocation-mismatch?scope=&mismatch_category=&sort_by=` — Mismatch Scores (`Need Index - Allocation Intensity Score`), quadrant classifications, Donor HHI, and regional inequality.
- `GET /api/development/country-analysis?country_code=CF&compare_code=IN&weights=` — Deep country comparison with `2015–2025` historical trends and per-indicator Need contributions.
- `GET /api/development/sector-analysis?scope=&sector_domain=&country=` — DAC Sector domains paired with WDI domain need scores and country-sector Spearman correlations.
- `GET /api/development/statistical-analysis?scope=&weights=` — Pearson `r`, Spearman `rho` (`95% CI`), OLS regression (`R^2`), and One-Way ANOVA (`Need` quartiles & `Income` groups) with explicit `H0`/`H1` and limitations.
- `GET /api/development/recommendations?scope=` — Evidence-based recommendations separating Verified Observations, Contributing Factors, Hypotheses, Uncertainty, and Actions.
- `GET /api/development/configs` & `POST /api/development/configs` — List and save named indicator weight presets (Analyst/Admin RBAC).

## Practitioner Workflows, RAG Assistant & Geospatial Network (`routes_intelligence.py`)
- `GET /api/search?q=&limit=6` — Unified Global Search across recipient countries, reporting donors, OECD DAC sectors, and IATI activity IDs/titles.
- `GET /api/geospatial/map-data?currency=USD&year_start=2015&year_end=2026&sector_domain=&donor=&metric=` — Sector- and donor-filtered country geospatial flows overlaid with Need Index & Mismatch Scores.
- `GET /api/network/stakeholders?country_code=IN&donor=&sector_domain=&limit=50` — PySpark Gold `donor_recipient_network` edges + Bronze/Silver/Gold `medallion_lineage.json` counts.
- `POST /api/assistant/query` & `GET /api/assistant/export?query=&format=md|pdf` — Grounded Scikit-Learn TF-IDF + DataStore RAG Research Assistant returning cited documents, verified facts, and explicit limitations, with downloadable Markdown/PDF research briefs.
- `GET /api/proposals/analyze` & `GET /api/proposals/export?country_code=IN&sector_domain=&target_budget_usd=5000000&format=md|pdf` — Proposal Intelligence matching target country/sector needs with historically active donors, >180d start-delay risk, unbudgeted transaction rates, and Gold implementing partners.
- `GET /api/impact/monitoring?country_code=IN` — Longitudinal `2015–2025` WDI outcome indicator deltas paired with country project completion rates and cumulative disbursement series (explicitly non-causal observational monitoring).

## Poverty vs. Aid, Healthcare vs. Aid, Subnational Geospatial & PySpark Performance Lab
- `GET /api/development/poverty-aid` & `GET /api/development/poverty-aid/export?format=csv|pdf` — Module 1 analysis combining `SI.POV.DDAY`, `NY.GDP.PCAP.CD`, `NY.GNP.PCAP.CD`, `SP.POP.TOTL`, income levels, high-poverty/low-aid cohorts, adequacy tiers, and correlation tests.
- `GET /api/development/health-aid` & `GET /api/development/health-aid/export?format=csv|pdf` — Module 2 analysis across 6 World Bank healthcare indicators (`SH.XPD.CHEX.GD.ZS`, `SP.DYN.IMRT.IN`, `SH.DYN.MORT`, `SP.DYN.LE00.IN`, `SH.STA.MMRT`, `SH.MED.PHYS.ZS`) paired with DAC Health-sector disbursements and investigation flags.
- `GET /api/spark/performance` — Module 6 measured PySpark `4.3.0` execution benchmarks (`18` real runs across partitions, repartition vs coalesce, cache vs persist, broadcast vs shuffle joins, shuffle partitions, and Parquet vs CSV compression/speedup).
- `GET /api/geospatial/subnational?limit=150&sector=` — Module 7 subnational geocoded activity clusters (`2,386` activities, `8,586` coordinate pins) plus strictly separated Commitments (`2,11`), Disbursements (`3`), and Actual Expenditures (`4`).
