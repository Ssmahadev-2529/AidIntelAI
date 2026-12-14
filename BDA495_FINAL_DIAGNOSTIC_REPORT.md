# BDA-495 Final Diagnostic Report: Root-Cause Analysis of Global Development Aid Flows

**Platform:** AIDINTEL (`https://aidintel-ai.vercel.app/`, API: `https://aidintel-backend.onrender.com/`)  
**Data Sources:**
1. **IATI Datastore Extract**: `Activity.csv` (`8,303` raw / `8,215` deduplicated), `Budgets.csv` (`63,169` raw / `62,465` clean), `Transactions.csv` (`60,772` raw / `59,931` clean Type-3 disbursements).
2. **World Bank WDI API v2 (`source=2`)**: `35,709` non-null observations (`2010–2025`) across `15` socioeconomic, poverty, and healthcare indicators matching `179/185` IATI country codes (`6` non-WDI small territories left unscored without fabrication) + `PA.NUS.FCRF` (`531` annual FX rates across `15` currencies).

---

## 1. Scientific Investigation Findings (Traceable to Real Outputs)

### Q1. Does Aid Allocation Align with Poverty Levels? (Module 1)
- Across `137` co-recipient countries with verified `$2.15/day` poverty data (`mean = 14.04%`):
  - **Spearman rank correlation (Poverty vs. Aid/Capita)**: `rho = 0.3878` (`p = 3e-06`) — statistically significant monotonic rank association.
  - **Pearson correlation (Poverty vs. `log1p(Aid/Capita)`)**: `r = 0.0519` (`p = 0.546748`) — linear proportionality is weak due to severe scatter outliers and India-anchored portfolio structure.
  - **Mann–Whitney U Test (High Poverty `>=15%` vs. Low Poverty `<15%`)**: Statistically significant stochastic difference (`p = 0.003308`).
  - **Structural Outliers**: `24` High-Poverty / Low-Aid co-recipient countries exhibit `$2.15/day` poverty `>= 20%` yet sit in the `"High need + low funding"` quadrant, whereas `5` Low-Poverty (`<10%`) partners sit in `"Low need + high funding"`.

### Q2. Are Healthcare Needs Reflected in Aid Allocation? (Module 2)
- Integrating `6` World Bank health indicators (`SH.XPD.CHEX.GD.ZS` Health Expenditure `% GDP`, `SP.DYN.IMRT.IN` Infant Mortality, `SH.DYN.MORT` Under-5 Mortality, `SP.DYN.LE00.IN` Life Expectancy, `SH.STA.MMRT` Maternal Mortality Ratio, `SH.MED.PHYS.ZS` Physicians/1,000):
  - Total FX-converted DAC Health & Reproductive Health disbursements (`120–130`): **`$544,660,090.85 USD`** across `184` co-recipients (`29` countries score High Health Need `>= 60`, **`9` countries flagged** for `< $500k` Health-sector inflows).
  - **Mann–Whitney U Test (High Health Need `>=50` vs. Lower Health Need)**: **`p = 0.068019` (Not significant at `alpha = 0.05`)** — demonstrating that aggregate multi-country inflows do NOT significantly favor high-health-burden co-recipients unless actively targeted by Health-sector donors.

### Q3. Statistical Hypothesis Validation Summary (Module 5)
- **Welch Independent Sample t-test (DNI `>=50` vs. `<50` on `log1p(Aid/Capita)`)**: `p = 0.013947` (`significant at alpha=0.05`, Levene equality check enforced).
- **Chi-Square Test of Independence (World Bank Income Group × Aid Alignment Quadrant)**: `p < 0.0001` (`significant at alpha=0.05`).
- **Methodological Guardrail**: Cross-sectional significance never establishes causation; co-recipient figures reflect shares of India-anchored regional grants rather than total global ODA.

### Q4. Subnational Geospatial Coverage & IATI Flow Separation (Modules 7 & 9)
- Extracted **`2,386` geocoded activities (`8,586` subnational coordinate pins, `2,695` spatial clusters)** directly from `Activity.csv` `location_point_pos` & `location_name_narrative`.
- Strictly isolated all historical IATI transaction streams (`34` currency rows):
  - **Commitments (Types `2` & `11`)**: e.g., USD `$142.15B` (`3,292` activities)
  - **Disbursements (Type `3`)**: USD `$92.59B` all-years (`$75.49B` in reconciled 2015–2026 `Transactions.csv`)
  - **Actual Expenditures (Type `4`)**: USD `$2.03B` (`1,201` activities), GBP `£355.01M` (`177` activities), EUR `€52.65M` (`43` activities).

### Q5. Root-Cause Diagnostics (Module 8 — 10 Verified Patterns)
- Unbudgeted disbursements, Original-vs-Revised budget shifts (`-21,449` superseded rows filtered), Pre-2015/Post-2026 reporting horizon mismatches, Pipeline vs Closed lifecycle differences, Schedule delay correlations, Negative accounting reversals (`-2,096` tx rows in `Transactions.csv`), Multi-country percentage dilution (`661` regional activities), Single-donor HHI concentration (`>= 5,000`), Sectoral WASH/Education shortfalls vs Infrastructure, and `6` non-WDI territory indicator gaps.
