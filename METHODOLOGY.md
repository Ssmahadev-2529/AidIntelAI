# Methodology: Data Cleaning, Integration & Financial Computation

---

## 1. Data Validation & Cleaning Rules (`src/data_validation.py`, `src/data_cleaning.py`)
1. **String & Identifier Standardization**: Trimmed whitespace and stripped stray UTF-8 BOMs (`\ufeff`) from all string keys.
2. **Activity Deduplication**: Ranked multiple snapshots of the same `iati_identifier` by `last_updated_datetime DESC, dataset_generated_datetime DESC`, retaining `8,215` authoritative records and quarantining `88` superseded/duplicate rows to `processed/rejected/activity/`.
3. **Quarantine Policy**:
   - **Budgets (`704` quarantined out of `63,169`)**:
     - `NEGATIVE_BUDGET_VALUE` (`514` rows)
     - `DUPLICATE_BUDGET_RECORD` (`101` rows)
     - `END_BEFORE_START` (`51` rows, including `26` that were also negative)
     - `OUT_OF_RANGE_YEAR` (`38` rows outside `1990–2055`)
   - **Transactions (`841` quarantined out of `60,772`)**:
     - `EXACT_DUPLICATE_TRANSACTION` (`841` exact full-row duplicates, preserving `1,935` valid negative accounting reversals in `processed/clean/transactions/`).
4. **Effective Currency Resolution**: `COALESCE(NULLIF(value_currency, ''), NULLIF(default_currency, ''))`, achieving `100%` currency resolution without inventing FX rates.
5. **Revised-over-Original Budget Precedence**: Within each `(iati_identifier, period_start_date, period_end_date, effective_currency)`, if a `Revised (2)` budget exists, `Original (1)` rows (`21,449` rows) are flagged `is_superseded_original = true` and assigned `effective_budget_amount = 0.0` so budgets are never double-counted.

---

## 2. Weighting & Anti-Double-Counting Integration (`src/data_integration.py`)
- **Preventing Cartesian Fan-Out**: Instead of joining `Budgets` (`62,465` rows) directly to `Transactions` (`59,931` rows)—which would explode to `1,224,384` rows—each dataset is pre-aggregated independently to `(iati_identifier, currency, year)`, combined via `full_outer` join, and enriched via `left` join with deduplicated `Activity` metadata.
- **Sector Normalization (`activity_sectors`)**: Filters to OECD DAC 5-digit vocabulary (`sector_vocabulary = '1'`) whenever present per activity and normalizes `sector_percentage` so `SUM(sector_weight) == 1.0` for all `8,215` activities (`0` cross-vocabulary double counting).
- **Country Normalization (`activity_countries`)**: Uses `recipient_country_percentage` (defaulting to equal split when missing) so `SUM(country_weight) == 1.0` across multi-country projects.

---

## 3. Financial Formulas & Strict Comparability Rules (`src/transaction_analysis.py`)
- **Net vs. Gross Disbursements**:
  - `Gross Disbursement = SUM(tx_value)` where `tx_value > 0`
  - `Net Disbursement = SUM(tx_value)` (including negative accounting reversals)
- **Aligned Comparability Scope (`ALIGNED_COMPARABLE`)**:
  - Because `Transactions.csv` spans `2015-01-01` to `2026-12-08`, direct comparison metrics are restricted to activities and years inside the **`2015–2026`** window with **`aligned_budget_2015_2026 > 0`** in the **exact same native currency**:
  $$\text{Funding Gap} = \text{Aligned Effective Budget}_{2015\text{–}2026} - \text{Net Disbursement}_{2015\text{–}2026}$$
  $$\text{Utilization \%} = \left(\frac{\text{Net Disbursement}_{2015\text{–}2026}}{\text{Aligned Effective Budget}_{2015\text{–}2026}}\right) \times 100$$
- **No Unverified FX Conversion**: All `16` currencies are analyzed independently; cross-currency totals are never summed together.
