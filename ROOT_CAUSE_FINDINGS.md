# Root-Cause Findings: Evidence-Based Analysis for Review Panel

> **Governance & Ethics Note:** Every finding below distinguishes **verified dataset facts** from **candidate operational explanations**. Unusual funding gaps, over-disbursements, or accounting reversals do **not** imply fraud, corruption, or misuse of funds.

---

## Finding 1: Large Disbursements Without Corresponding Budget Records (`UNBUDGETED_DISBURSEMENT` & Zero-Budget Activities)
1. **What happened?**  
   Nearly half of all transacted projects in the dataset (`3,481` USD activity-currency entries out of `5,245` USD entries, plus `3,429` unique activities across all currencies) record disbursements in `Transactions.csv` without usable positive `2015–2026` budgets in `Budgets.csv`.
2. **What evidence supports it?**  
   - From `utilization_overall_by_currency.csv` & `rc_unbudgeted_donors.csv`:
     - **USD**: `USD 39,023,456,674.39` (`USD 39.02B`) net disbursements across `3,481` unbudgeted / zero-aligned-budget entries—exceeding the `USD 36.47B` disbursed on comparable budgeted activities!
     - **Top contributors**: Asian Development Bank (`USD 30.81B` across `336` activities; `INR 10.10B` across `28` activities), World Bank zero-aligned-budget (`USD 3.05B` across `64` activities) & zero-value-budget-only (`USD 1.82B` across `16` activities), Denmark (`DKK 2.02B` across `85` activities), British International Investment plc (`USD 1.30B` across `57` activities), GlobalGiving (`1,859` USD activities = `USD 32.77M`).
3. **What could explain it?**  
   Many multilateral development banks, impact investors, and crowdfunding platforms publish IATI `<transaction>` streams without populating annual `<budget>` XML blocks, or only report zero-value (`0.0`) placeholder budgets.
4. **What is the limitation?**  
   Because `budget_not_provided` is missing (`99.89%` null in `Activity.csv`), we cannot confirm from the CSV alone whether a publisher omitted `<budget>` deliberately under IATI rules or due to export gaps.
5. **What conclusion can safely be drawn?**  
   **Confirmed reporting asymmetry**: Unbudgeted disbursements must be isolated from the Utilization denominator (`Disbursement / Budget`), otherwise portfolio utilization is mathematically distorted.

---

## Finding 2: Negative Funding Gaps (`>100%` Utilization) Driven by Downward Budget Revisions
1. **What happened?**  
   Across the `1,763` comparable USD activities (`2015–2026`), net disbursements (`USD 36.47B`) exceed effective Revised-precedence budgets (`USD 30.42B`), yielding a portfolio-wide negative funding gap of `USD -6.05B` (`119.90%` utilization), concentrated heavily in World Bank (`44000`) projects.
2. **What evidence supports it?**  
   - From `rc_budget_revisions.csv`: Across `238` USD activities (`14,415` periods in `2015–2026`) that contain **both** `Original (1)` and `Revised (2)` budget entries for identical periods:
     - **Sum of Original Budgets**: `USD 50,413,920,432.49` (`USD 50.41B`)
     - **Sum of Revised Budgets**: `USD 22,406,775,642.23` (`USD 22.41B`)
     - **Net Revision Delta**: `USD -28,007,144,790.26` (`-55.55%`), with `8,206` downward period revisions vs. `78` upward revisions.
   - By contrast, in **EUR** (`607` comparable projects, `0` superseded Original rows), utilization is `66.30%` (`EUR 3.42B` positive gap); in **GBP** (`783` comparable projects), utilization is `66.09%` (`GBP 595.04M` positive gap).
3. **What could explain it?**  
   When multi-year sovereign loans undergo mid-course restructurings, partial cancellations, or updated forward projections, IATI `Revised (2)` budgets replace earlier `Original (1)` projections at lower amounts while cumulative actual disbursements track closer to original loan commitments.
4. **What is the limitation?**  
   `Budgets.csv` does not include a narrative reason code for why each `Revised` entry changed from `Original`, so project-specific restructuring causes cannot be verified without external loan documents.
5. **What conclusion can safely be drawn?**  
   **Confirmed structural driver**: Naive summing of `Original + Revised` would double-count `USD 50.41B` + `USD 22.41B`, whereas using `Revised` alone shifts baseline denominators downward by `-55.55%`, mathematically explaining `>100%` utilization on World Bank projects.

---

## Finding 3: Reporting-Period Horizon Mismatch (`Pre-2015` & `Post-2026` Budgets)
1. **What happened?**  
   Over a third of effective USD budgets (`36.53%`) fall outside the `2015–2026` transaction reporting window.
2. **What evidence supports it?**  
   - From `rc_period_mismatch.csv`:
     - **USD** (`USD 47.92B` total effective budget): `USD 5.98B` is pre-2015, `USD 30.42B` is `2015–2026`, and `USD 11.53B` is post-2026 (`36.53%` outside `Transactions.csv`).
     - **GBP**: `27.63%` outside window (`GBP 539.68M` pre-2015 + `GBP 130.45M` post-2026).
     - **EUR**: `15.13%` outside window (`EUR 1.52B` pre-2015 + `EUR 285.56M` post-2026).
3. **What could explain it?**  
   `Transactions.csv` was extracted strictly for `2015-01-01` to `2026-12-08`, whereas `Budgets.csv` preserves legacy pre-2015 schedules and forward-looking `2027–2055` multi-year projections.
4. **What is the limitation?**  
   Pre-2015 disbursements exist only as unexploded arrays in `Activity.csv`, not in `Transactions.csv`.
5. **What conclusion can safely be drawn?**  
   **Confirmed temporal boundary**: Comparing total all-year budgets against `2015–2026` transactions would create artificial unspent gaps; enforcing the `2015–2026` overlap eliminates this bias.

---

## Finding 4: Project Lifecycle Status & Schedule Variance
1. **What happened?**  
   Utilization varies sharply by project lifecycle status and date completeness.
2. **What evidence supports it?**  
   - From `rc_activity_status.csv` (USD comparable portfolio):
     - `Pipeline / Identification (1)` (`94` projects): `0.75%` utilization (`USD 1.11B` budget vs `USD 8.31M` disbursed)
     - `Closed (4)` (`609` projects): `71.17%` utilization (`USD 2.18B` vs `USD 1.55B`)
     - `Implementation (2)` (`672` projects): `109.93%` utilization (`USD 4.79B` vs `USD 5.27B`)
     - `Finalisation (3)` (`388` projects): `132.73%` utilization (`USD 22.33B` vs `USD 29.65B`)
   - From `rc_schedule_delays.csv` (USD): Activities missing planned/actual dates (`51` projects) show `59.43%` utilization vs `119.35%` (`ON_TIME_OR_EARLY`, `1,142` projects), `131.06%` (`MODERATE_DELAY 1–180d`, `224` projects), and `131.26%` (`MAJOR_DELAY >180d`, `346` projects).
3. **What could explain it?**  
   Pipeline projects have approved budgets before disbursements begin; projects with extended end dates (`>180d`) remain open longer to disburse across extended timelines (and overlap with downward budget revisions), whereas projects lacking schedule dates correlate with incomplete reporting.
4. **What is the limitation?**  
   `COALESCE(end_delay_days, start_delay_days)` aggregates start and end variances together and does not capture mid-project disbursement milestone schedules.
5. **What conclusion can safely be drawn?**  
   Lifecycle stage strongly explains low utilization on Pipeline (`0.75%`) and early-stage Implementation projects (`52.25%` in EUR, `59.63%` in GBP), whereas schedule-delay buckets show **observed correlation rather than isolated causation**.

---

## Finding 5: Accounting Reversals (`transaction_value < 0`) & Multi-Country / Currency Scope
1. **What happened?**  
   `1,935` clean disbursement rows contain negative values (accounting reversals/adjustments), and `661` activities span multiple countries alongside India (`IN`).
2. **What evidence supports it?**  
   - From `tx_type_and_currency.csv` & `rc_reversals_by_donor.csv`: USD reversals total `USD -283.67M` (`207` rows against `USD 75.78B` gross); DKK reversals total `DKK -146.36M` (`447` rows); CAD reversals total `CAD -144.30M` (`21` rows, including `DFATD` `-56.06%` of its reversal-affected project gross).
   - From `rc_multicountry_effects.csv`: Multi-country USD projects (`288` in USD total; `195` comparable) have average India share `37.65%` (remaining share belongs to partner nations).
3. **What could explain it?**  
   Negative transactions represent refund recoveries, currency/accounting reclassifications, or cancelled tranche adjustments; multi-country regional grants allocate budgets across multiple countries.
4. **What is the limitation?**  
   Without transaction-level counterparty audit trails or FX tables, reversals cannot be linked to specific original vouchers, and multi-country projects without `recipient_country_percentage` rely on equal-weight splits.
5. **What conclusion can safely be drawn?**  
   **Confirmed accounting & attribution mechanics**: Preserving negative reversals (`Net = Gross + Reversals`) and applying `country_weight` avoids overstating net aid delivered to India.
