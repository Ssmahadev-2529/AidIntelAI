"""Phase 7B, 7C & 7D: Transaction, Budget Utilization, and Unusual Pattern Analysis."""

from pathlib import Path

from pyspark.sql import functions as F

from src import config
from src.spark_session import create_spark_session, get_logger, read_parquet, write_parquet

logger = get_logger("transaction_analysis")


def _export_table(df, name: str, out_dir: Path) -> None:
    """Persist analytical table as Parquet and CSV."""
    write_parquet(df, out_dir / name, num_partitions=1)
    pdf = df.toPandas()
    pdf.to_csv(out_dir / f"{name}.csv", index=False, encoding="utf-8")


def run_transaction_and_utilization_analysis(spark=None) -> dict:
    """Run Phase 7B transaction analytics, 7C utilization/gap metrics, and 7D pattern detection."""
    own_spark = spark is None
    if own_spark:
        spark = create_spark_session("BDA495-Phase7BC-TxAndUtilization")

    tx_out = config.OUTPUT_DIR / "transactions"
    util_out = config.OUTPUT_DIR / "utilization"
    tx_out.mkdir(parents=True, exist_ok=True)
    util_out.mkdir(parents=True, exist_ok=True)

    clean_tx = read_parquet(spark, config.CLEAN_DIR / "transactions")
    fact_cy = read_parquet(spark, config.INTEGRATED_DIR / "activity_currency_year_fact")
    act_sum = read_parquet(spark, config.INTEGRATED_DIR / "activity_currency_summary")
    act_sec = read_parquet(spark, config.CLEAN_DIR / "activity_sectors")
    act_ctry = read_parquet(spark, config.CLEAN_DIR / "activity_countries")

    clean_tx.createOrReplaceTempView("clean_tx")
    fact_cy.createOrReplaceTempView("fact_cy")
    act_sum.createOrReplaceTempView("act_sum")
    act_sec.createOrReplaceTempView("act_sec")
    act_ctry.createOrReplaceTempView("act_ctry")

    # --- 7B. Transaction Analysis ---
    logger.info("Computing transaction type and currency summaries...")
    tx_type_dist = spark.sql("""
        SELECT
            tx_type_code,
            tx_type_name,
            effective_currency AS currency,
            COUNT(*) AS tx_count,
            COUNT(DISTINCT iati_identifier) AS activity_count,
            SUM(CASE WHEN is_reversal THEN 1 ELSE 0 END) AS reversal_count,
            SUM(CASE WHEN is_zero_tx THEN 1 ELSE 0 END) AS zero_tx_count,
            ROUND(SUM(gross_disbursement), 2) AS gross_disbursement,
            ROUND(SUM(CASE WHEN is_reversal THEN tx_value_num ELSE 0.0 END), 2) AS reversal_amount,
            ROUND(SUM(net_disbursement), 2) AS net_disbursement
        FROM clean_tx
        GROUP BY tx_type_code, tx_type_name, effective_currency
        ORDER BY net_disbursement DESC
    """)
    _export_table(tx_type_dist, "tx_type_and_currency", tx_out)

    tx_by_country = spark.sql("""
        SELECT
            c.country_code,
            s.currency,
            COUNT(DISTINCT s.iati_identifier) AS activity_count,
            ROUND(SUM(s.net_disbursement_2015_2026 * c.country_weight), 2) AS weighted_net_disbursement,
            ROUND(SUM(s.gross_disbursement_2015_2026 * c.country_weight), 2) AS weighted_gross_disbursement,
            ROUND(SUM(s.net_disbursement_2015_2026), 2) AS unweighted_activity_tx_exposure
        FROM act_sum s
        INNER JOIN act_ctry c ON s.iati_identifier = c.iati_identifier
        WHERE s.tx_count > 0
        GROUP BY c.country_code, s.currency
        ORDER BY weighted_net_disbursement DESC
    """)
    _export_table(tx_by_country, "tx_by_country", tx_out)

    tx_by_sector = spark.sql("""
        SELECT
            sec.sector_code,
            MAX(sec.sector_name) AS sector_name,
            sec.sector_vocabulary,
            s.currency,
            COUNT(DISTINCT s.iati_identifier) AS activity_count,
            ROUND(SUM(s.net_disbursement_2015_2026 * sec.sector_weight), 2) AS weighted_net_disbursement,
            ROUND(SUM(s.gross_disbursement_2015_2026 * sec.sector_weight), 2) AS weighted_gross_disbursement,
            ROUND(SUM(s.net_disbursement_in_weighted * sec.sector_weight), 2) AS weighted_net_disbursement_in_only
        FROM act_sum s
        INNER JOIN act_sec sec ON s.iati_identifier = sec.iati_identifier
        WHERE s.tx_count > 0
        GROUP BY sec.sector_code, sec.sector_vocabulary, s.currency
        ORDER BY weighted_net_disbursement DESC
    """)
    _export_table(tx_by_sector, "tx_by_sector", tx_out)

    tx_by_donor = spark.sql("""
        SELECT
            reporting_org_ref,
            MAX(reporting_org_name) AS reporting_org_name,
            currency,
            COUNT(DISTINCT iati_identifier) AS activity_count,
            SUM(tx_count) AS tx_count,
            SUM(reversal_count) AS reversal_count,
            ROUND(SUM(gross_disbursement_2015_2026), 2) AS gross_disbursement,
            ROUND(SUM(reversal_amount_2015_2026), 2) AS reversal_amount,
            ROUND(SUM(net_disbursement_2015_2026), 2) AS net_disbursement,
            ROUND(SUM(net_disbursement_in_weighted), 2) AS net_disbursement_in_weighted
        FROM act_sum
        WHERE tx_count > 0
        GROUP BY reporting_org_ref, currency
        ORDER BY net_disbursement DESC
    """)
    _export_table(tx_by_donor, "tx_by_donor", tx_out)

    tx_by_year = spark.sql("""
        WITH yearly AS (
            SELECT
                year,
                currency,
                COUNT(DISTINCT iati_identifier) AS activity_count,
                SUM(tx_count) AS tx_count,
                ROUND(SUM(gross_disbursement_amount), 2) AS gross_disbursement,
                ROUND(SUM(reversal_amount), 2) AS reversal_amount,
                ROUND(SUM(net_disbursement_amount), 2) AS net_disbursement,
                ROUND(SUM(net_disbursement_in_weighted), 2) AS net_disbursement_in_weighted
            FROM fact_cy
            WHERE has_tx_in_cell = true
            GROUP BY year, currency
        )
        SELECT
            *,
            LAG(net_disbursement) OVER (PARTITION BY currency ORDER BY year) AS prev_year_disbursement,
            ROUND(
                CASE
                    WHEN LAG(net_disbursement) OVER (PARTITION BY currency ORDER BY year) > 0
                    THEN ((net_disbursement - LAG(net_disbursement) OVER (PARTITION BY currency ORDER BY year))
                          / LAG(net_disbursement) OVER (PARTITION BY currency ORDER BY year)) * 100.0
                    ELSE NULL
                END, 2
            ) AS yoy_change_pct
        FROM yearly
        ORDER BY currency, year
    """)
    _export_table(tx_by_year, "tx_by_year", tx_out)

    # --- 7C. Comparable Budget Utilization & Funding Gap Analysis ---
    logger.info("Computing strictly comparable budget vs disbursement utilization metrics...")
    util_overall = spark.sql("""
        SELECT
            currency,
            COUNT(DISTINCT CASE WHEN comparability_status = 'ALIGNED_COMPARABLE' THEN iati_identifier END) AS comparable_activities,
            ROUND(SUM(CASE WHEN comparability_status = 'ALIGNED_COMPARABLE' THEN aligned_budget_2015_2026 ELSE 0.0 END), 2) AS comparable_budget_2015_2026,
            ROUND(SUM(CASE WHEN comparability_status = 'ALIGNED_COMPARABLE' THEN net_disbursement_2015_2026 ELSE 0.0 END), 2) AS comparable_disbursement_2015_2026,
            ROUND(SUM(CASE WHEN comparability_status = 'ALIGNED_COMPARABLE' THEN aligned_funding_gap ELSE 0.0 END), 2) AS comparable_funding_gap,
            ROUND(
                CASE
                    WHEN SUM(CASE WHEN comparability_status = 'ALIGNED_COMPARABLE' THEN aligned_budget_2015_2026 ELSE 0.0 END) > 0
                    THEN (SUM(CASE WHEN comparability_status = 'ALIGNED_COMPARABLE' THEN net_disbursement_2015_2026 ELSE 0.0 END)
                          / SUM(CASE WHEN comparability_status = 'ALIGNED_COMPARABLE' THEN aligned_budget_2015_2026 ELSE 0.0 END)) * 100.0
                    ELSE NULL
                END, 2
            ) AS comparable_utilization_pct,
            COUNT(DISTINCT CASE WHEN comparability_status != 'ALIGNED_COMPARABLE' AND tx_count > 0 THEN iati_identifier END) AS unbudgeted_tx_activities,
            ROUND(SUM(CASE WHEN comparability_status != 'ALIGNED_COMPARABLE' THEN net_disbursement_2015_2026 ELSE 0.0 END), 2) AS unbudgeted_disbursement_2015_2026,
            ROUND(SUM(pre_2015_budget + post_2026_budget), 2) AS out_of_window_budget_all_activities
        FROM act_sum
        GROUP BY currency
        ORDER BY comparable_budget_2015_2026 DESC
    """)
    _export_table(util_overall, "utilization_overall_by_currency", util_out)

    util_by_donor = spark.sql("""
        SELECT
            reporting_org_ref,
            MAX(reporting_org_name) AS reporting_org_name,
            currency,
            COUNT(DISTINCT iati_identifier) AS comparable_activities,
            ROUND(SUM(aligned_budget_2015_2026), 2) AS aligned_budget_2015_2026,
            ROUND(SUM(net_disbursement_2015_2026), 2) AS net_disbursement_2015_2026,
            ROUND(SUM(aligned_funding_gap), 2) AS funding_gap,
            ROUND(
                CASE WHEN SUM(aligned_budget_2015_2026) > 0
                THEN (SUM(net_disbursement_2015_2026) / SUM(aligned_budget_2015_2026)) * 100.0
                ELSE NULL END, 2
            ) AS utilization_pct
        FROM act_sum
        WHERE comparability_status = 'ALIGNED_COMPARABLE'
        GROUP BY reporting_org_ref, currency
        ORDER BY aligned_budget_2015_2026 DESC
    """)
    _export_table(util_by_donor, "utilization_by_donor", util_out)

    util_by_sector = spark.sql("""
        SELECT
            sec.sector_code,
            MAX(sec.sector_name) AS sector_name,
            s.currency,
            COUNT(DISTINCT s.iati_identifier) AS comparable_activities,
            ROUND(SUM(s.aligned_budget_2015_2026 * sec.sector_weight), 2) AS weighted_aligned_budget,
            ROUND(SUM(s.net_disbursement_2015_2026 * sec.sector_weight), 2) AS weighted_net_disbursement,
            ROUND(SUM(s.aligned_funding_gap * sec.sector_weight), 2) AS weighted_funding_gap,
            ROUND(
                CASE WHEN SUM(s.aligned_budget_2015_2026 * sec.sector_weight) > 0
                THEN (SUM(s.net_disbursement_2015_2026 * sec.sector_weight)
                      / SUM(s.aligned_budget_2015_2026 * sec.sector_weight)) * 100.0
                ELSE NULL END, 2
            ) AS utilization_pct
        FROM act_sum s
        INNER JOIN act_sec sec ON s.iati_identifier = sec.iati_identifier
        WHERE s.comparability_status = 'ALIGNED_COMPARABLE'
        GROUP BY sec.sector_code, s.currency
        ORDER BY weighted_aligned_budget DESC
    """)
    _export_table(util_by_sector, "utilization_by_sector", util_out)

    util_by_year = spark.sql("""
        SELECT
            f.year,
            f.currency,
            COUNT(DISTINCT f.iati_identifier) AS comparable_activities,
            ROUND(SUM(f.effective_budget_amount), 2) AS aligned_budget,
            ROUND(SUM(f.net_disbursement_amount), 2) AS net_disbursement,
            ROUND(SUM(f.effective_budget_amount - f.net_disbursement_amount), 2) AS funding_gap,
            ROUND(
                CASE WHEN SUM(f.effective_budget_amount) > 0
                THEN (SUM(f.net_disbursement_amount) / SUM(f.effective_budget_amount)) * 100.0
                ELSE NULL END, 2
            ) AS utilization_pct
        FROM fact_cy f
        INNER JOIN (
            SELECT DISTINCT iati_identifier, currency
            FROM act_sum
            WHERE comparability_status = 'ALIGNED_COMPARABLE'
        ) c ON f.iati_identifier = c.iati_identifier AND f.currency = c.currency
        WHERE f.in_aligned_window = true
        GROUP BY f.year, f.currency
        ORDER BY f.currency, f.year
    """)
    _export_table(util_by_year, "utilization_by_year", util_out)

    # --- 7D. Unusual Funding Patterns ---
    logger.info("Flagging unusual funding patterns...")
    unusual = spark.sql("""
        SELECT
            iati_identifier,
            title_narrative,
            reporting_org_name,
            activity_status_code,
            activity_status_name,
            primary_sector_name,
            currency,
            comparability_status,
            ROUND(aligned_budget_2015_2026, 2) AS aligned_budget_2015_2026,
            ROUND(net_disbursement_2015_2026, 2) AS net_disbursement_2015_2026,
            ROUND(gross_disbursement_2015_2026, 2) AS gross_disbursement_2015_2026,
            ROUND(reversal_amount_2015_2026, 2) AS reversal_amount_2015_2026,
            ROUND(aligned_funding_gap, 2) AS aligned_funding_gap,
            ROUND(aligned_utilization_pct, 2) AS aligned_utilization_pct,
            CASE
                WHEN comparability_status = 'ALIGNED_COMPARABLE' AND aligned_utilization_pct > 150.0 THEN 'OVER_DISBURSED_GT_150PCT'
                WHEN comparability_status = 'ALIGNED_COMPARABLE' AND aligned_utilization_pct < 10.0 AND activity_status_code IN ('3', '4') THEN 'CLOSED_LOW_UTILIZATION_LT_10PCT'
                WHEN gross_disbursement_2015_2026 > 0 AND ABS(reversal_amount_2015_2026) / gross_disbursement_2015_2026 > 0.20 THEN 'HIGH_REVERSAL_RATIO_GT_20PCT'
                WHEN comparability_status = 'UNBUDGETED_DISBURSEMENT' AND net_disbursement_2015_2026 > 1000000 THEN 'UNBUDGETED_LARGE_DISBURSEMENT'
                WHEN comparability_status = 'CURRENCY_MISMATCH_UNBUDGETED_CCY' THEN 'CURRENCY_MISMATCH_BETWEEN_BUDGET_AND_TX'
                ELSE 'NORMAL_OR_OTHER'
            END AS pattern_flag
        FROM act_sum
        WHERE
            (comparability_status = 'ALIGNED_COMPARABLE' AND (aligned_utilization_pct > 150.0 OR (aligned_utilization_pct < 10.0 AND activity_status_code IN ('3', '4'))))
            OR (gross_disbursement_2015_2026 > 0 AND ABS(reversal_amount_2015_2026) / gross_disbursement_2015_2026 > 0.20)
            OR (comparability_status = 'UNBUDGETED_DISBURSEMENT' AND net_disbursement_2015_2026 > 1000000)
            OR (comparability_status = 'CURRENCY_MISMATCH_UNBUDGETED_CCY')
        ORDER BY ABS(COALESCE(aligned_funding_gap, net_disbursement_2015_2026)) DESC
    """)
    _export_table(unusual, "unusual_funding_patterns", util_out)

    logger.info("Phase 7B/C/D transaction & utilization analysis complete.")
    if own_spark:
        spark.stop()
    return {"tx_out": str(tx_out), "util_out": str(util_out)}


if __name__ == "__main__":
    run_transaction_and_utilization_analysis()
