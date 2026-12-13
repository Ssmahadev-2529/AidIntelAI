"""PySpark Development Need Index, Aid Intensity, and Allocation Mismatch Engine.

Joins multi-year World Bank WDI indicators (data/wdi/wdi_indicators.parquet) with cleaned
IATI country & sector bridge tables and WDI historical FX rates (data/fx_rates_wdi.csv)
using Spark SQL & DataFrames without double-counting multi-country or multi-sector flows.

Distinguishes transparently:
- Planned/Effective Budgets (Budgets.csv types 1 & 2) vs. Actual Disbursements (Transactions.csv type 3)
- Converted USD flows (WDI PA.NUS.FCRF rates) vs. Unconverted native remainders (e.g. XDR, post-2025)
- India Anchor portfolio (IN) vs. Multi-Country Co-Recipient allocations (184 partner countries)
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict

import pandas as pd
from pyspark.sql import Window
from pyspark.sql import functions as F

from backend.app.services.need_scoring import WDI_INDICATORS, compute_development_need_and_mismatch_scores
from src import config
from src.spark_session import create_spark_session, get_logger, read_parquet, write_parquet
from src.wdi_ingestion import WDI_DIR

logger = get_logger("development_need_analysis")
DEV_OUT_DIR = config.OUTPUT_DIR / "development_need"


def _export_table(df, name: str, out_dir: Path) -> int:
    rows = write_parquet(df, out_dir / name, num_partitions=1)
    pdf = df.toPandas()
    pdf.to_csv(out_dir / f"{name}.csv", index=False, encoding="utf-8")
    return int(rows)


def _map_sector_domain_expr():
    code_u = F.upper(F.trim(F.coalesce(F.col("sector_code"), F.lit(""))))
    vocab = F.trim(F.coalesce(F.col("sector_vocabulary"), F.lit("")))
    p2 = F.substring(code_u, 1, 2)
    return (
        F.when((vocab == "1") & p2.isin("12", "13"), F.lit("Health & Reproductive Health"))
        .when((vocab == "1") & (p2 == "11"), F.lit("Education & Skills"))
        .when((vocab == "1") & (p2 == "14"), F.lit("Water Supply & Sanitation"))
        .when((vocab == "1") & p2.isin("21", "22", "23"), F.lit("Energy & Physical Infrastructure"))
        .when(
            (vocab == "1") & p2.isin("16", "24", "25", "31", "32", "33", "51", "52", "53"),
            F.lit("Poverty, Social & Livelihoods"),
        )
        .otherwise(F.lit("Governance, Environment & Multi-Sector"))
    )


def run_development_need_pipeline(spark=None) -> Dict:
    """Execute PySpark joins, FX conversions, Need Index, and Mismatch aggregations."""
    DEV_OUT_DIR.mkdir(parents=True, exist_ok=True)
    own_spark = spark is None
    if own_spark:
        spark = create_spark_session("BDA495-Phase7E-DevelopmentNeed")

    wdi_panel_path = WDI_DIR / "wdi_indicators.parquet"
    wdi_ctry_path = WDI_DIR / "wdi_countries.parquet"
    fx_csv_path = config.BASE_DIR / "data" / "fx_rates_wdi.csv"
    if not wdi_panel_path.exists() or not wdi_ctry_path.exists():
        raise FileNotFoundError("Missing data/wdi/*.parquet. Run `python -m src.wdi_ingestion` first.")

    logger.info("Loading cleaned IATI Parquet datasets and WDI/FX tables into Spark...")
    fact_cy = read_parquet(spark, config.INTEGRATED_DIR / "activity_currency_year_fact")
    act_ctry = read_parquet(spark, config.CLEAN_DIR / "activity_countries")
    act_sec = read_parquet(spark, config.CLEAN_DIR / "activity_sectors")

    wdi_ind_df = spark.read.parquet(str(wdi_panel_path))
    wdi_ctry_df = spark.read.parquet(str(wdi_ctry_path))
    fx_df = (
        spark.read.option("header", "true")
        .csv(str(fx_csv_path))
        .select(
            F.upper(F.trim("currency")).alias("currency"),
            F.col("year").cast("int").alias("year"),
            F.col("usd_per_unit").cast("double").alias("usd_per_unit"),
        )
    )

    # 1. FX-convert activity_currency_year_fact rows within [2015, 2026]; keep missing rates separate
    fact_aligned = fact_cy.filter(F.col("year").between(config.ALIGNED_START_YEAR, config.ALIGNED_END_YEAR))
    fact_fx = fact_aligned.join(F.broadcast(fx_df), ["currency", "year"], "left").withColumn(
        "has_fx_rate", F.col("usd_per_unit").isNotNull() & (F.col("usd_per_unit") > 0)
    ).withColumn(
        "effective_budget_usd",
        F.when(F.col("has_fx_rate"), F.col("effective_budget_amount") * F.col("usd_per_unit")).otherwise(F.lit(0.0)),
    ).withColumn(
        "net_disbursement_usd",
        F.when(F.col("has_fx_rate"), F.col("net_disbursement_amount") * F.col("usd_per_unit")).otherwise(F.lit(0.0)),
    ).withColumn(
        "gross_disbursement_usd",
        F.when(F.col("has_fx_rate"), F.col("gross_disbursement_amount") * F.col("usd_per_unit")).otherwise(F.lit(0.0)),
    ).withColumn(
        "unconverted_budget_flag",
        (~F.col("has_fx_rate")) & (F.abs(F.col("effective_budget_amount")) > 0),
    ).withColumn(
        "unconverted_disb_flag",
        (~F.col("has_fx_rate")) & (F.abs(F.col("net_disbursement_amount")) > 0),
    )

    # 2. Country x Year weighted USD allocation (conserves sum across countries == total USD)
    ctry_year_aid = (
        fact_fx.join(act_ctry.select("iati_identifier", "country_code", "country_weight"), "iati_identifier", "inner")
        .withColumn("w_budget_usd", F.col("effective_budget_usd") * F.col("country_weight"))
        .withColumn("w_disb_usd", F.col("net_disbursement_usd") * F.col("country_weight"))
        .withColumn("w_gross_usd", F.col("gross_disbursement_usd") * F.col("country_weight"))
        .groupBy("country_code", "year")
        .agg(
            F.countDistinct("iati_identifier").alias("activity_count"),
            F.countDistinct("reporting_org_ref").alias("donor_count"),
            F.round(F.sum("w_budget_usd"), 2).alias("weighted_budget_usd"),
            F.round(F.sum("w_disb_usd"), 2).alias("weighted_disbursement_usd"),
            F.round(F.sum("w_gross_usd"), 2).alias("weighted_gross_disbursement_usd"),
            F.sum(F.when(F.col("unconverted_disb_flag"), 1).otherwise(0)).alias("unconverted_disb_cells"),
        )
    )

    # Pivot annual WDI indicators on (country_code, year) inside [2015, 2025] using dot-free column names
    ind_col_list = [s.indicator_code.replace(".", "_") for s in WDI_INDICATORS]
    wdi_ind_safe = wdi_ind_df.filter(F.col("year").between(2015, 2025)).withColumn(
        "ind_col", F.regexp_replace("indicator_code", "\\.", "_")
    )
    wdi_pivoted_yr = (
        wdi_ind_safe.groupBy("country_code", "year")
        .pivot("ind_col", ind_col_list)
        .agg(F.first("value"))
    )

    country_year_panel = (
        ctry_year_aid.join(wdi_pivoted_yr, ["country_code", "year"], "left")
        .join(F.broadcast(wdi_ctry_df), "country_code", "left")
        .withColumn(
            "aid_per_capita_usd",
            F.when(F.col("SP_POP_TOTL") > 0, F.round(F.col("weighted_disbursement_usd") / F.col("SP_POP_TOTL"), 4)),
        )
        .withColumn(
            "aid_pct_of_gdp",
            F.when(
                (F.col("SP_POP_TOTL") > 0) & (F.col("NY_GDP_PCAP_CD") > 0),
                F.round(
                    (F.col("weighted_disbursement_usd") / (F.col("SP_POP_TOTL") * F.col("NY_GDP_PCAP_CD"))) * 100.0,
                    6,
                ),
            ),
        )
        .orderBy("country_code", "year")
    )
    rows_panel = _export_table(country_year_panel, "country_need_and_aid_panel", DEV_OUT_DIR)
    logger.info("Wrote country_need_and_aid_panel (%d rows)", rows_panel)

    # 3. Country-level Donor HHI Concentration & Multi-Country Anchor Flag
    ctry_donor_shares = (
        fact_fx.join(act_ctry.select("iati_identifier", "country_code", "country_weight"), "iati_identifier", "inner")
        .withColumn("w_disb_usd", F.col("net_disbursement_usd") * F.col("country_weight"))
        .groupBy("country_code", "reporting_org_ref")
        .agg(F.sum("w_disb_usd").alias("donor_disb_usd"))
        .filter(F.col("donor_disb_usd") > 0)
    )
    w_ctry = Window.partitionBy("country_code")
    ctry_hhi = (
        ctry_donor_shares.withColumn("ctry_pos_total", F.sum("donor_disb_usd").over(w_ctry))
        .withColumn("share_sq", F.pow((F.col("donor_disb_usd") / F.col("ctry_pos_total")) * 100.0, 2))
        .groupBy("country_code")
        .agg(
            F.round(F.sum("share_sq"), 2).alias("donor_hhi"),
            F.max("donor_disb_usd").alias("top_donor_usd"),
            F.first("reporting_org_ref").alias("largest_donor_ref"),
        )
    )
    # Exact largest donor per country
    w_top_don = Window.partitionBy("country_code").orderBy(F.desc("donor_disb_usd"))
    top_don = (
        ctry_donor_shares.withColumn("_rn", F.row_number().over(w_top_don))
        .filter("_rn == 1")
        .select(
            "country_code",
            F.col("reporting_org_ref").alias("top_donor_ref"),
            F.round("donor_disb_usd", 2).alias("top_donor_disb_usd"),
        )
    )

    # Cumulative country-level aid summary across 2015-2026
    ctry_aid_totals = (
        fact_fx.join(
            act_ctry.select("iati_identifier", "country_code", "country_weight"),
            "iati_identifier",
            "inner",
        )
        .withColumn("w_budget_usd", F.col("effective_budget_usd") * F.col("country_weight"))
        .withColumn("w_disb_usd", F.col("net_disbursement_usd") * F.col("country_weight"))
        .withColumn("w_gross_usd", F.col("gross_disbursement_usd") * F.col("country_weight"))
        .groupBy("country_code")
        .agg(
            F.countDistinct("iati_identifier").alias("activity_count"),
            F.countDistinct(F.when(F.col("is_multi_country") == False, F.col("iati_identifier"))).alias("single_country_activities"),  # noqa: E712
            F.countDistinct(F.when(F.col("is_multi_country") == True, F.col("iati_identifier"))).alias("multi_country_activities"),  # noqa: E712
            F.countDistinct("reporting_org_ref").alias("donor_count"),
            F.avg("country_weight").alias("avg_country_weight"),
            F.round(F.sum("w_budget_usd"), 2).alias("weighted_budget_usd"),
            F.round(F.sum("w_disb_usd"), 2).alias("weighted_disbursement_usd"),
            F.round(F.sum("w_gross_usd"), 2).alias("weighted_gross_disbursement_usd"),
            F.round(F.sum("effective_budget_usd"), 2).alias("unweighted_budget_exposure_usd"),
            F.round(F.sum("net_disbursement_usd"), 2).alias("unweighted_disbursement_exposure_usd"),
            F.sum(F.when(F.col("unconverted_disb_flag"), 1).otherwise(0)).alias("unconverted_disb_cells"),
            F.min("year").alias("first_aid_year"),
            F.max("year").alias("last_aid_year"),
        )
        .join(ctry_hhi.select("country_code", "donor_hhi"), "country_code", "left")
        .join(top_don, "country_code", "left")
        .withColumn(
            "scope_tier",
            F.when(F.col("country_code") == "IN", F.lit("INDIA_ANCHOR_PORTFOLIO")).otherwise(F.lit("MULTI_COUNTRY_CO_RECIPIENT")),
        )
        .withColumn(
            "budget_utilization_pct",
            F.when(F.col("weighted_budget_usd") > 0, F.round((F.col("weighted_disbursement_usd") / F.col("weighted_budget_usd")) * 100.0, 2)),
        )
    )

    # 4. Latest non-null WDI observation per (country_code, indicator_code) inside [2015, 2025]
    # Note: strictly non-fabricated; preserves each indicator's exact observation year
    w_latest = Window.partitionBy("country_code", "ind_col").orderBy(F.desc("year"))
    wdi_latest = wdi_ind_safe.withColumn("_rn", F.row_number().over(w_latest)).filter("_rn == 1")

    # Pivot both values and exact observation years
    latest_vals = wdi_latest.groupBy("country_code").pivot("ind_col", ind_col_list).agg(F.first("value"))
    latest_yrs = wdi_latest.groupBy("country_code").pivot("ind_col", ind_col_list).agg(F.first("year"))
    for c_alias in ind_col_list:
        latest_yrs = latest_yrs.withColumnRenamed(c_alias, f"{c_alias}__yr")

    merged_ctry = (
        wdi_ctry_df.join(ctry_aid_totals, "country_code", "left")
        .join(latest_vals, "country_code", "left")
        .join(latest_yrs, "country_code", "left")
        .fillna(0.0, subset=["weighted_budget_usd", "weighted_disbursement_usd", "weighted_gross_disbursement_usd"])
        .fillna(0, subset=["activity_count", "donor_count", "unconverted_disb_cells"])
    )

    # Add GDP & Aid Intensity metrics
    merged_ctry = merged_ctry.withColumn(
        "total_gdp_usd",
        F.when(
            (F.col("SP_POP_TOTL") > 0) & (F.col("NY_GDP_PCAP_CD") > 0),
            F.col("SP_POP_TOTL") * F.col("NY_GDP_PCAP_CD"),
        ),
    ).withColumn(
        "aid_per_capita_usd",
        F.when(F.col("SP_POP_TOTL") > 0, F.round(F.col("weighted_disbursement_usd") / F.col("SP_POP_TOTL"), 4)),
    ).withColumn(
        "annualized_aid_per_capita_usd",
        F.when(F.col("SP_POP_TOTL") > 0, F.round((F.col("weighted_disbursement_usd") / 11.0) / F.col("SP_POP_TOTL"), 4)),
    ).withColumn(
        "aid_pct_of_gdp",
        F.when(
            F.col("total_gdp_usd") > 0,
            F.round((F.col("weighted_disbursement_usd") / F.col("total_gdp_usd")) * 100.0, 6),
        ),
    )

    # Export clean merged country WDI + aid snapshot first, then score cleanly in Spark & Python
    pdf = merged_ctry.toPandas()
    scored_pdf = compute_development_need_and_mismatch_scores(pdf)
    scored_sdf = spark.createDataFrame(scored_pdf)
    rows_ctry = _export_table(scored_sdf, "country_need_index_summary", DEV_OUT_DIR)
    logger.info("Wrote country_need_index_summary (%d rows)", rows_ctry)

    # 5. Sector-Level Mismatch Matrix (exact country_weight * sector_weight conservation)
    sec_domain_df = act_sec.withColumn("sector_domain", _map_sector_domain_expr())
    ctry_sec_aid = (
        fact_fx.join(act_ctry.select("iati_identifier", "country_code", "country_weight"), "iati_identifier", "inner")
        .join(sec_domain_df.select("iati_identifier", "sector_domain", "sector_weight"), "iati_identifier", "inner")
        .withColumn("w_budget_usd", F.col("effective_budget_usd") * F.col("country_weight") * F.col("sector_weight"))
        .withColumn("w_disb_usd", F.col("net_disbursement_usd") * F.col("country_weight") * F.col("sector_weight"))
        .groupBy("country_code", "sector_domain")
        .agg(
            F.countDistinct("iati_identifier").alias("activity_count"),
            F.countDistinct("reporting_org_ref").alias("donor_count"),
            F.round(F.sum("w_budget_usd"), 2).alias("sector_budget_usd"),
            F.round(F.sum("w_disb_usd"), 2).alias("sector_disbursement_usd"),
        )
    )
    sec_pdf = ctry_sec_aid.toPandas()
    sec_enriched = build_sector_mismatch_table(sec_pdf, scored_pdf)
    rows_sec = _export_table(spark.createDataFrame(sec_enriched), "sector_need_mismatch", DEV_OUT_DIR)
    logger.info("Wrote sector_need_mismatch (%d rows)", rows_sec)

    # 6. Regional & Income Group Inequality Summary via Spark SQL
    scored_sdf.createOrReplaceTempView("ctry_need")
    reg_summary = spark.sql("""
        SELECT
            region_name,
            income_level_name,
            COUNT(*) AS country_count,
            SUM(CASE WHEN need_index IS NOT NULL THEN 1 ELSE 0 END) AS scored_countries,
            ROUND(AVG(need_index), 2) AS avg_need_index,
            ROUND(AVG(CASE WHEN scope_tier = 'MULTI_COUNTRY_CO_RECIPIENT' THEN aid_per_capita_usd END), 4) AS avg_co_recipient_aid_per_capita,
            ROUND(SUM(weighted_budget_usd), 2) AS total_weighted_budget_usd,
            ROUND(SUM(weighted_disbursement_usd), 2) AS total_weighted_disbursement_usd,
            ROUND(AVG(donor_hhi), 2) AS avg_donor_hhi,
            SUM(CASE WHEN mismatch_category = 'HIGH_NEED_LOW_AID_IN_PORTFOLIO' THEN 1 ELSE 0 END) AS high_need_low_aid_count
        FROM ctry_need
        GROUP BY region_name, income_level_name
        ORDER BY avg_need_index DESC NULLS LAST, total_weighted_disbursement_usd DESC
    """)
    rows_reg = _export_table(reg_summary, "regional_inequality_summary", DEV_OUT_DIR)
    logger.info("Wrote regional_inequality_summary (%d rows)", rows_reg)

    # Provenance & Reconciliation Summary
    total_fx_bud = float(fact_fx.agg(F.sum("effective_budget_usd")).collect()[0][0] or 0.0)
    total_fx_disb = float(fact_fx.agg(F.sum("net_disbursement_usd")).collect()[0][0] or 0.0)
    total_sec_disb = float(sec_enriched["sector_disbursement_usd"].sum())
    total_ctry_disb = float(scored_pdf["weighted_disbursement_usd"].sum())

    recon_summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "aligned_window": f"{config.ALIGNED_START_YEAR}-{config.ALIGNED_END_YEAR}",
        "tables_written": {
            "country_need_and_aid_panel": rows_panel,
            "country_need_index_summary": rows_ctry,
            "sector_need_mismatch": rows_sec,
            "regional_inequality_summary": rows_reg,
        },
        "financial_conservation_usd": {
            "fact_fx_net_disbursement_usd": round(total_fx_disb, 2),
            "country_weighted_sum_usd": round(total_ctry_disb, 2),
            "sector_country_weighted_sum_usd": round(total_sec_disb, 2),
            "fact_fx_effective_budget_usd": round(total_fx_bud, 2),
        },
    }
    (DEV_OUT_DIR / "development_pipeline_summary.json").write_text(json.dumps(recon_summary, indent=2), encoding="utf-8")

    if own_spark:
        spark.stop()
    return recon_summary


def build_sector_mismatch_table(sec_pdf: pd.DataFrame, ctry_scored_pdf: pd.DataFrame) -> pd.DataFrame:
    """Pair country-sector USD aid with corresponding WDI domain need scores."""
    domain_to_need_col = {
        "Health & Reproductive Health": "health_need_score",
        "Education & Skills": "education_need_score",
        "Water Supply & Sanitation": "water_need_score",
        "Energy & Physical Infrastructure": "energy_infra_need_score",
        "Poverty, Social & Livelihoods": "poverty_econ_need_score",
        "Governance, Environment & Multi-Sector": "need_index",
    }
    cols_keep = [
        "country_code",
        "country_name",
        "region_name",
        "income_level_name",
        "scope_tier",
        "SP_POP_TOTL",
        "weighted_disbursement_usd",
        "need_index",
        "health_need_score",
        "education_need_score",
        "water_need_score",
        "energy_infra_need_score",
        "poverty_econ_need_score",
    ]
    c_sub = ctry_scored_pdf[[c for c in cols_keep if c in ctry_scored_pdf.columns]].rename(
        columns={"SP_POP_TOTL": "population", "weighted_disbursement_usd": "country_total_disb_usd"}
    )
    merged = sec_pdf.merge(c_sub, on="country_code", how="left")
    merged["sector_share_of_country_pct"] = merged.apply(
        lambda r: round((float(r["sector_disbursement_usd"]) / float(r["country_total_disb_usd"])) * 100.0, 2)
        if pd.notna(r["country_total_disb_usd"]) and float(r["country_total_disb_usd"]) > 0
        else None,
        axis=1,
    )
    merged["sector_aid_per_capita_usd"] = merged.apply(
        lambda r: round(float(r["sector_disbursement_usd"]) / float(r["population"]), 4)
        if pd.notna(r["population"]) and float(r["population"]) > 0
        else None,
        axis=1,
    )
    merged["domain_need_score"] = merged.apply(
        lambda r: r.get(domain_to_need_col.get(str(r["sector_domain"]), "need_index")),
        axis=1,
    )
    return merged


if __name__ == "__main__":
    res = run_development_need_pipeline()
    print(json.dumps(res, indent=2))
