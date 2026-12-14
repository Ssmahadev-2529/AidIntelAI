-- ============================================================================
-- BDA-495 / AIDINTEL – Spark SQL Analytical Query Collection
-- Grounded directly against processed PySpark Parquet layers:
--   clean_activity, clean_budgets, clean_transactions, clean_countries,
--   clean_sectors, integrated_fact_cy, wdi_indicators, subnational_pins
-- ============================================================================

-- Q1. Currency-Isolated Original (1) vs Revised (2) Budget Resolution & Totals
SELECT
    effective_currency AS currency,
    COUNT(DISTINCT iati_identifier) AS budgeted_activities,
    SUM(CASE WHEN is_superseded_original THEN 1 ELSE 0 END) AS superseded_original_rows,
    ROUND(SUM(CASE WHEN is_effective_budget AND in_aligned_window THEN effective_budget_amount ELSE 0.0 END), 2) AS aligned_effective_budget_2015_2026
FROM clean_budgets
GROUP BY effective_currency
ORDER BY aligned_effective_budget_2015_2026 DESC;

-- Q2. IATI Transaction Type & Negative Reversal Isolation (No Mixing Across Flow Types)
SELECT
    tx_type_code,
    tx_type_name,
    effective_currency AS currency,
    COUNT(*) AS tx_count,
    SUM(CASE WHEN is_reversal THEN 1 ELSE 0 END) AS reversal_count,
    ROUND(SUM(gross_disbursement), 2) AS gross_disbursement,
    ROUND(SUM(net_disbursement), 2) AS net_disbursement
FROM clean_transactions
GROUP BY tx_type_code, tx_type_name, effective_currency
ORDER BY net_disbursement DESC;

-- Q3. Anti-Double-Counting Multi-Country Percentage-Weighted Disbursement Check
SELECT
    c.country_code,
    f.currency,
    COUNT(DISTINCT f.iati_identifier) AS activity_count,
    ROUND(SUM(f.effective_budget_amount * c.country_weight), 2) AS weighted_budget,
    ROUND(SUM(f.net_disbursement_amount * c.country_weight), 2) AS weighted_net_disbursement
FROM integrated_fact_cy f
INNER JOIN clean_countries c
    ON f.iati_identifier = c.iati_identifier
WHERE f.year BETWEEN 2015 AND 2026
GROUP BY c.country_code, f.currency
ORDER BY weighted_net_disbursement DESC;

-- Q4. Separated Embedded Activity Commitments vs Disbursements vs Actual Expenditures (USD)
SELECT
    flow_category,
    currency,
    transaction_rows,
    activity_count,
    native_amount,
    fx_converted_usd
FROM flow_separation_by_currency
ORDER BY flow_category, fx_converted_usd DESC;

-- Q5. Donor Herfindahl-Hirschman Index (HHI) Concentration Risk Across Co-Recipients
WITH donor_country_disb AS (
    SELECT
        c.country_code,
        f.reporting_org_ref,
        SUM(f.net_disbursement_amount * fx.usd_per_unit * c.country_weight) AS donor_usd
    FROM integrated_fact_cy f
    INNER JOIN clean_countries c ON f.iati_identifier = c.iati_identifier
    INNER JOIN fx_rates_wdi fx ON f.currency = fx.currency AND f.year = fx.year
    WHERE f.year BETWEEN 2015 AND 2026
      AND c.country_code <> 'IN'
    GROUP BY c.country_code, f.reporting_org_ref
    HAVING SUM(f.net_disbursement_amount * fx.usd_per_unit * c.country_weight) > 0
),
country_totals AS (
    SELECT country_code, SUM(donor_usd) AS ctry_usd
    FROM donor_country_disb
    GROUP BY country_code
)
SELECT
    d.country_code,
    COUNT(DISTINCT d.reporting_org_ref) AS active_donors,
    ROUND(SUM(POW((d.donor_usd / ct.ctry_usd) * 100.0, 2)), 2) AS donor_hhi
FROM donor_country_disb d
INNER JOIN country_totals ct ON d.country_code = ct.country_code
GROUP BY d.country_code
ORDER BY donor_hhi DESC;

-- Q6. World Bank WDI Latest Observed Poverty & Healthcare Indicators vs Aid Intensity
SELECT
    country_code,
    country_name,
    income_level_name,
    need_index,
    dni_tier,
    aid_alignment_score,
    alignment_quadrant,
    SI_POV_DDAY AS poverty_headcount_pct,
    SH_STA_MMRT AS maternal_mortality_100k,
    SP_DYN_IMRT_IN AS infant_mortality_1k,
    ROUND(aid_per_capita_usd, 4) AS aid_per_capita_usd
FROM country_need_index_summary
WHERE country_code <> 'IN' AND need_index IS NOT NULL
ORDER BY need_index DESC, aid_per_capita_usd ASC;
