# AIDINTEL Data Dictionary & Development Need Formulas

## 1. Development Need Index Mathematical Specification

### Indicator Normalization (`0–100`, Higher = Greater Need)
For each observed World Bank WDI indicator $i$ across countries $c$ (using `NY_GDP_PCAP_CD` log10-transformed prior to inversion):
- **Higher-is-more-need** (`SI.POV.DDAY`, `SH.DYN.MORT`, `SL.UEM.TOTL.ZS`):
  $$\text{norm}_{c,i} = 100 \times \frac{x_{c,i} - \min(x_i)}{\max(x_i) - \min(x_i)}$$
- **Higher-is-less-need** (`SP.DYN.LE00.IN`, `SE.SEC.ENRR`, `SE.PRM.ENRR`, `EG.ELC.ACCS.ZS`, `SH.H2O.BASW.ZS`, $\log_{10}(\text{NY.GDP.PCAP.CD})$):
  $$\text{norm}_{c,i} = 100 \times \frac{\max(x_i) - x_{c,i}}{\max(x_i) - \min(x_i)}$$

### Missing-Data-Aware Weight Re-Normalization
Given configurable indicator weights $w_i \ge 0$ (defaults: Poverty `0.20`, Health `0.22`, Education `0.15`, Infrastructure `0.20`, Economic `0.23`), if country $c$ has valid observations on $k \ge \text{min\_indicators}$ (`4` default):
$$\text{NeedIndex}_c = \frac{\sum_{i \in \text{obs}(c)} w_i \cdot \text{norm}_{c,i}}{\sum_{i \in \text{obs}(c)} w_i}$$
Countries with $k < 4$ or no WDI match (`MS`, `NU`, `SH`, `TK`, `TW`, `WF`) remain `NULL` (`INSUFFICIENT_DATA`).

### Allocation Intensity & Mismatch Score (`-100` to `+100`)
Within the multi-country co-recipient cohort (`country_code != 'IN'`):
$$\text{AllocIntensity}_c = 100 \times \frac{\ln(1 + \text{AidPerCapita}_c) - \min \ln(1 + \text{AidPerCapita})}{\max \ln(1 + \text{AidPerCapita}) - \min \ln(1 + \text{AidPerCapita})}$$
$$\text{MismatchScore}_c = \text{NeedIndex}_c - \text{AllocIntensity}_c$$
- `HIGH_NEED_LOW_AID_IN_PORTFOLIO`: `NeedIndex >= 50` and `MismatchScore >= +20`
- `LOW_NEED_HIGH_AID_IN_PORTFOLIO`: `NeedIndex < 50` and `MismatchScore <= -20`
- `HIGH_NEED_HIGH_AID`: `NeedIndex >= 50` and `AllocIntensity >= 50`
- `DATASET_ANCHOR_PORTFOLIO`: India (`IN`), anchor of all 8,215 activities

---

## 2. PySpark Parquet Output Schema (`output/development_need/`)

| Table | Rows | Key Columns |
|---|---:|---|
| `country_need_and_aid_panel` | `1,801` | `country_code`, `year`, `weighted_budget_usd`, `weighted_disbursement_usd`, `aid_per_capita_usd`, `aid_pct_of_gdp`, WDI annual columns |
| `country_need_index_summary` | `185` | `country_code`, `scope_tier`, `donor_hhi`, `need_index`, `allocation_intensity_score`, `mismatch_score`, `mismatch_category`, domain need scores |
| `sector_need_mismatch` | `703` | `country_code`, `sector_domain`, `sector_budget_usd`, `sector_disbursement_usd`, `sector_share_of_country_pct`, `sector_aid_per_capita_usd`, `domain_need_score` |
| `regional_inequality_summary` | `22` | `region_name`, `income_level_name`, `country_count`, `avg_need_index`, `avg_co_recipient_aid_per_capita`, `total_weighted_disbursement_usd` |
