"""Phase 7A: Funding Allocation Analysis using PySpark & Spark SQL."""

from pathlib import Path

from pyspark.sql import functions as F

from src import config
from src.spark_session import create_spark_session, get_logger, read_parquet, write_parquet

logger = get_logger("budget_analysis")


def _export_table(df, name: str, out_dir: Path) -> None:
    """Persist analytical table as Parquet and single compact CSV for reporting/UI."""
    write_parquet(df, out_dir / name, num_partitions=1)
    pdf = df.toPandas()
    pdf.to_csv(out_dir / f"{name}.csv", index=False, encoding="utf-8")


def run_budget_analysis(spark=None) -> dict:
    """Compute allocation aggregations across currency, country, sector, donor, project, and year."""
    own_spark = spark is None
    if own_spark:
        spark = create_spark_session("BDA495-Phase7A-BudgetAnalysis")

    out_dir = config.OUTPUT_DIR / "budget"
    out_dir.mkdir(parents=True, exist_ok=True)

    fact_cy = read_parquet(spark, config.INTEGRATED_DIR / "activity_currency_year_fact")
    act_sum = read_parquet(spark, config.INTEGRATED_DIR / "activity_currency_summary")
    act_sec = read_parquet(spark, config.CLEAN_DIR / "activity_sectors")
    act_ctry = read_parquet(spark, config.CLEAN_DIR / "activity_countries")

    fact_cy.createOrReplaceTempView("fact_cy")
    act_sum.createOrReplaceTempView("act_sum")
    act_sec.createOrReplaceTempView("act_sec")
    act_ctry.createOrReplaceTempView("act_ctry")

    logger.info("Computing budget allocation by currency...")
    by_currency = spark.sql("""
        SELECT
            currency,
            COUNT(DISTINCT CASE WHEN total_effective_budget_all_years > 0 OR effective_budget_rows > 0 THEN iati_identifier END) AS budgeted_activities,
            SUM(effective_budget_rows) AS effective_budget_rows,
            SUM(superseded_original_rows) AS superseded_original_rows,
            ROUND(SUM(total_effective_budget_all_years), 2) AS total_effective_budget,
            ROUND(SUM(aligned_budget_2015_2026), 2) AS aligned_budget_2015_2026,
            ROUND(SUM(pre_2015_budget), 2) AS pre_2015_budget,
            ROUND(SUM(post_2026_budget), 2) AS post_2026_budget,
            ROUND(SUM(aligned_budget_in_weighted), 2) AS aligned_budget_in_weighted
        FROM act_sum
        WHERE total_effective_budget_all_years > 0 OR effective_budget_rows > 0
        GROUP BY currency
        ORDER BY total_effective_budget DESC
    """)
    _export_table(by_currency, "budget_by_currency", out_dir)

    logger.info("Computing budget allocation by country (proportional multi-country weighting)...")
    by_country = spark.sql("""
        SELECT
            c.country_code,
            s.currency,
            COUNT(DISTINCT s.iati_identifier) AS activity_count,
            ROUND(SUM(s.total_effective_budget_all_years * c.country_weight), 2) AS weighted_total_budget,
            ROUND(SUM(s.aligned_budget_2015_2026 * c.country_weight), 2) AS weighted_aligned_budget_2015_2026,
            ROUND(SUM(s.total_effective_budget_all_years), 2) AS unweighted_activity_budget_exposure
        FROM act_sum s
        INNER JOIN act_ctry c ON s.iati_identifier = c.iati_identifier
        WHERE s.total_effective_budget_all_years > 0
        GROUP BY c.country_code, s.currency
        ORDER BY weighted_total_budget DESC
    """)
    _export_table(by_country, "budget_by_country", out_dir)

    logger.info("Computing budget allocation by DAC sector (weighted, no cross-vocabulary double counting)...")
    by_sector = spark.sql("""
        SELECT
            sec.sector_code,
            MAX(sec.sector_name) AS sector_name,
            sec.sector_vocabulary,
            s.currency,
            COUNT(DISTINCT s.iati_identifier) AS activity_count,
            ROUND(SUM(s.total_effective_budget_all_years * sec.sector_weight), 2) AS weighted_total_budget,
            ROUND(SUM(s.aligned_budget_2015_2026 * sec.sector_weight), 2) AS weighted_aligned_budget_2015_2026,
            ROUND(SUM(s.aligned_budget_in_weighted * sec.sector_weight), 2) AS weighted_aligned_budget_in_only
        FROM act_sum s
        INNER JOIN act_sec sec ON s.iati_identifier = sec.iati_identifier
        WHERE s.total_effective_budget_all_years > 0
        GROUP BY sec.sector_code, sec.sector_vocabulary, s.currency
        ORDER BY weighted_total_budget DESC
    """)
    _export_table(by_sector, "budget_by_sector", out_dir)

    logger.info("Computing budget allocation by donor...")
    by_donor = spark.sql("""
        SELECT
            reporting_org_ref,
            MAX(reporting_org_name) AS reporting_org_name,
            currency,
            COUNT(DISTINCT iati_identifier) AS activity_count,
            ROUND(SUM(total_effective_budget_all_years), 2) AS total_effective_budget,
            ROUND(SUM(aligned_budget_2015_2026), 2) AS aligned_budget_2015_2026,
            ROUND(SUM(original_budget_2015_2026), 2) AS original_budget_2015_2026,
            ROUND(SUM(revised_budget_2015_2026), 2) AS revised_budget_2015_2026,
            ROUND(SUM(aligned_budget_in_weighted), 2) AS aligned_budget_in_weighted
        FROM act_sum
        WHERE total_effective_budget_all_years > 0
        GROUP BY reporting_org_ref, currency
        ORDER BY total_effective_budget DESC
    """)
    _export_table(by_donor, "budget_by_donor", out_dir)

    logger.info("Computing project-level budget rankings...")
    by_project = spark.sql("""
        SELECT
            iati_identifier,
            title_narrative,
            reporting_org_ref,
            reporting_org_name,
            activity_status_name,
            recipient_country_code,
            is_multi_country,
            in_country_pct,
            primary_sector_code,
            primary_sector_name,
            currency,
            ROUND(total_effective_budget_all_years, 2) AS total_effective_budget,
            ROUND(aligned_budget_2015_2026, 2) AS aligned_budget_2015_2026,
            ROUND(pre_2015_budget, 2) AS pre_2015_budget,
            ROUND(post_2026_budget, 2) AS post_2026_budget,
            ROUND(aligned_budget_in_weighted, 2) AS aligned_budget_in_weighted
        FROM act_sum
        WHERE total_effective_budget_all_years > 0
        ORDER BY total_effective_budget DESC
    """)
    _export_table(by_project, "budget_by_project", out_dir)

    logger.info("Computing year-wise budget allocation...")
    by_year = spark.sql("""
        SELECT
            year,
            currency,
            in_aligned_window,
            COUNT(DISTINCT iati_identifier) AS activity_count,
            ROUND(SUM(effective_budget_amount), 2) AS total_effective_budget,
            ROUND(SUM(original_budget_amount), 2) AS original_budget_amount,
            ROUND(SUM(revised_budget_amount), 2) AS revised_budget_amount,
            ROUND(SUM(effective_budget_in_weighted), 2) AS effective_budget_in_weighted
        FROM fact_cy
        WHERE has_budget_in_cell = true
        GROUP BY year, currency, in_aligned_window
        ORDER BY year, currency
    """)
    _export_table(by_year, "budget_by_year", out_dir)

    logger.info("Phase 7A budget allocation analysis complete.")
    if own_spark:
        spark.stop()
    return {"output_dir": str(out_dir)}


if __name__ == "__main__":
    run_budget_analysis()
