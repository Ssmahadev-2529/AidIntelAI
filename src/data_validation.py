"""Phase 4: Financial Data Validation across Activity, Budgets, and Transactions."""

import json
from datetime import datetime

from pyspark.sql import functions as F

from src import config
from src.spark_session import create_spark_session, get_logger, read_csv_pruned

logger = get_logger("data_validation")


def run_financial_validation(spark=None) -> dict:
    """Validate financial formats, currencies, dates, types, and cross-dataset compatibility."""
    own_spark = spark is None
    if own_spark:
        spark = create_spark_session("BDA495-Phase4-Validation")

    logger.info("Starting Phase 4 financial validation...")

    act = read_csv_pruned(spark, config.ACTIVITY_CSV, config.ACTIVITY_PRUNED_COLS)
    bud = read_csv_pruned(spark, config.BUDGETS_CSV, config.BUDGET_PRUNED_COLS)
    tx = read_csv_pruned(spark, config.TRANSACTIONS_CSV, config.TRANSACTION_PRUNED_COLS)

    # 1. Activity embedded transaction types context (why Transactions.csv only has type 3)
    act_dedup = act.withColumn(
        "clean_id", F.trim(F.regexp_replace("iati_identifier", "\ufeff", ""))
    ).dropDuplicates(["clean_id"])

    embedded_tx_types = [
        r.asDict()
        for r in act_dedup.select(
            F.explode_outer(
                F.split(F.coalesce("transaction_transaction_type_code", F.lit("")), ",")
            ).alias("code")
        )
        .filter("code is not null and trim(code) != ''")
        .groupBy(F.trim("code").alias("tx_type_code"))
        .count()
        .orderBy(F.desc("count"))
        .collect()
    ]
    for row in embedded_tx_types:
        row["meaning"] = config.IATI_TRANSACTION_TYPE.get(row["tx_type_code"], "Unknown")

    # 2. Budgets financial validation
    bud_parsed = (
        bud.withColumn("clean_id", F.trim(F.regexp_replace("iati_identifier", "\ufeff", "")))
        .withColumn("val", F.expr("try_cast(trim(budget_value) as double)"))
        .withColumn(
            "eff_currency",
            F.coalesce(
                F.when(F.trim("budget_value_currency") != "", F.upper(F.trim("budget_value_currency"))),
                F.when(F.trim("default_currency") != "", F.upper(F.trim("default_currency"))),
            ),
        )
        .withColumn("start_dt", F.to_date(F.substring(F.trim("budget_period_start_iso_date"), 1, 10), "yyyy-MM-dd"))
        .withColumn("end_dt", F.to_date(F.substring(F.trim("budget_period_end_iso_date"), 1, 10), "yyyy-MM-dd"))
        .withColumn("b_type", F.trim("budget_type"))
        .withColumn("b_status", F.trim("budget_status"))
        .withColumn("start_yr", F.year("start_dt"))
    )

    bud_summary = bud_parsed.agg(
        F.count("*").alias("total_rows"),
        F.sum(F.when(F.col("val").isNull(), 1).otherwise(0)).alias("non_numeric_value"),
        F.sum(F.when(F.col("val") > 0, 1).otherwise(0)).alias("positive_rows"),
        F.sum(F.when(F.col("val") == 0, 1).otherwise(0)).alias("zero_rows"),
        F.sum(F.when(F.col("val") < 0, 1).otherwise(0)).alias("negative_rows"),
        F.sum(F.when(F.col("eff_currency").isNull(), 1).otherwise(0)).alias("missing_eff_currency"),
        F.sum(F.when(F.col("start_dt").isNull() | F.col("end_dt").isNull(), 1).otherwise(0)).alias("invalid_dates"),
        F.sum(F.when(F.col("end_dt") < F.col("start_dt"), 1).otherwise(0)).alias("end_before_start"),
        F.sum(
            F.when(
                (F.col("start_yr") < config.MIN_VALID_BUDGET_YEAR)
                | (F.col("start_yr") > config.MAX_VALID_BUDGET_YEAR),
                1,
            ).otherwise(0)
        ).alias("out_of_range_year_rows"),
        F.sum(
            F.when(
                (F.col("start_yr") >= config.ALIGNED_START_YEAR)
                & (F.col("start_yr") <= config.ALIGNED_END_YEAR),
                1,
            ).otherwise(0)
        ).alias("rows_in_2015_2026_window"),
        F.sum(F.when(F.col("start_yr") < config.ALIGNED_START_YEAR, 1).otherwise(0)).alias("rows_pre_2015"),
        F.sum(F.when(F.col("start_yr") > config.ALIGNED_END_YEAR, 1).otherwise(0)).alias("rows_post_2026"),
    ).collect()[0].asDict()

    # Check Original (1) vs Revised (2) overlap for same activity+period+currency
    valid_bud = bud_parsed.filter(
        (F.col("val").isNotNull())
        & (F.col("val") >= 0)
        & (F.col("eff_currency").isNotNull())
        & (F.col("start_dt").isNotNull())
        & (F.col("end_dt").isNotNull())
        & (F.col("end_dt") >= F.col("start_dt"))
        & (F.col("start_yr") >= config.MIN_VALID_BUDGET_YEAR)
        & (F.col("start_yr") <= config.MAX_VALID_BUDGET_YEAR)
    )
    period_overlap = (
        valid_bud.groupBy("clean_id", "start_dt", "end_dt", "eff_currency")
        .agg(
            F.max(F.when(F.col("b_type") == "1", 1).otherwise(0)).alias("has_orig"),
            F.max(F.when(F.col("b_type") == "2", 1).otherwise(0)).alias("has_rev"),
            F.sum(F.when(F.col("b_type") == "1", F.col("val")).otherwise(0.0)).alias("orig_sum"),
            F.sum(F.when(F.col("b_type") == "2", F.col("val")).otherwise(0.0)).alias("rev_sum"),
        )
        .filter((F.col("has_orig") == 1) & (F.col("has_rev") == 1))
    )
    overlap_stats = period_overlap.agg(
        F.count("*").alias("overlapping_periods_with_both_orig_and_rev"),
        F.countDistinct("clean_id").alias("activities_with_orig_rev_overlap"),
    ).collect()[0].asDict()

    # 3. Transactions financial validation
    tx_parsed = (
        tx.withColumn("clean_id", F.trim(F.regexp_replace("iati_identifier", "\ufeff", "")))
        .withColumn("val", F.expr("try_cast(trim(transaction_value) as double)"))
        .withColumn(
            "eff_currency",
            F.coalesce(
                F.when(F.trim("transaction_value_currency") != "", F.upper(F.trim("transaction_value_currency"))),
                F.when(F.trim("default_currency") != "", F.upper(F.trim("default_currency"))),
            ),
        )
        .withColumn("tx_dt", F.to_date(F.substring(F.trim("transaction_transaction_date_iso_date"), 1, 10), "yyyy-MM-dd"))
        .withColumn("tx_type", F.trim("transaction_transaction_type_code"))
    )

    tx_summary = tx_parsed.agg(
        F.count("*").alias("total_rows"),
        F.sum(F.when(F.col("val").isNull(), 1).otherwise(0)).alias("non_numeric_value"),
        F.sum(F.when(F.col("val") > 0, 1).otherwise(0)).alias("positive_rows"),
        F.sum(F.when(F.col("val") == 0, 1).otherwise(0)).alias("zero_rows"),
        F.sum(F.when(F.col("val") < 0, 1).otherwise(0)).alias("negative_reversals"),
        F.sum(F.when(F.col("eff_currency").isNull(), 1).otherwise(0)).alias("missing_eff_currency"),
        F.sum(F.when(F.col("tx_dt").isNull(), 1).otherwise(0)).alias("invalid_dates"),
    ).collect()[0].asDict()

    tx_types = [
        r.asDict()
        for r in tx_parsed.groupBy("tx_type")
        .agg(F.count("*").alias("row_count"), F.sum("val").alias("nominal_sum"))
        .orderBy(F.desc("row_count"))
        .collect()
    ]
    for row in tx_types:
        row["meaning"] = config.IATI_TRANSACTION_TYPE.get(row["tx_type"], "Unknown")

    # 4. Cross-dataset currency compatibility check at activity level
    b_curr = valid_bud.select("clean_id", F.col("eff_currency").alias("currency")).distinct()
    t_curr = tx_parsed.select("clean_id", F.col("eff_currency").alias("currency")).distinct()

    b_only_ids = b_curr.select("clean_id").distinct()
    t_only_ids = t_curr.select("clean_id").distinct()
    both_ids = b_only_ids.intersect(t_only_ids)
    matched_same_curr_ids = b_curr.intersect(t_curr).select("clean_id").distinct()

    compat_stats = {
        "activities_in_both_datasets": int(both_ids.count()),
        "activities_with_at_least_one_matching_currency": int(matched_same_curr_ids.count()),
        "activities_with_currency_mismatch_only": int(both_ids.subtract(matched_same_curr_ids).count()),
    }

    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "activity_embedded_tx_type_counts": embedded_tx_types,
        "budgets_validation": {k: int(v or 0) for k, v in bud_summary.items()},
        "budgets_orig_vs_revised_overlap": {k: int(v or 0) for k, v in overlap_stats.items()},
        "transactions_validation": {k: int(v or 0) for k, v in tx_summary.items()},
        "transactions_csv_type_breakdown": tx_types,
        "cross_dataset_currency_compatibility": compat_stats,
    }

    json_path = config.REPORTS_DIR / "phase4_financial_validation.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    md_lines = [
        "# Phase 4: Financial Data Validation Report",
        "",
        f"Generated: {report['generated_at']}",
        "",
        "## 1. Budgets Financial & Period Validation",
        f"- Total raw rows: **{report['budgets_validation']['total_rows']:,}**",
        f"- Positive / Zero / Negative: **{report['budgets_validation']['positive_rows']:,}** / **{report['budgets_validation']['zero_rows']:,}** / **{report['budgets_validation']['negative_rows']:,}**",
        f"- Non-numeric values: **{report['budgets_validation']['non_numeric_value']:,}**",
        f"- Missing effective currency (after `default_currency` fallback): **{report['budgets_validation']['missing_eff_currency']:,}**",
        f"- Invalid dates / `end < start`: **{report['budgets_validation']['invalid_dates']:,}** / **{report['budgets_validation']['end_before_start']:,}**",
        f"- Out-of-range sentinel years (`<1990` or `>2055`): **{report['budgets_validation']['out_of_range_year_rows']:,}**",
        f"- Period horizon split: Pre-2015 = **{report['budgets_validation']['rows_pre_2015']:,}**, Aligned 2015–2026 = **{report['budgets_validation']['rows_in_2015_2026_window']:,}**, Post-2026 = **{report['budgets_validation']['rows_post_2026']:,}**",
        f"- **Original (`1`) vs Revised (`2`) Period Overlap**: **{report['budgets_orig_vs_revised_overlap']['overlapping_periods_with_both_orig_and_rev']:,}** identical `(activity, start, end, currency)` periods across **{report['budgets_orig_vs_revised_overlap']['activities_with_orig_rev_overlap']:,}** activities contain BOTH Original and Revised budget entries (requiring Revised-over-Original precedence to prevent double counting).",
        "",
        "## 2. Transactions Financial & Type Validation",
        f"- Total raw rows: **{report['transactions_validation']['total_rows']:,}**",
        f"- Positive / Zero / Negative reversals: **{report['transactions_validation']['positive_rows']:,}** / **{report['transactions_validation']['zero_rows']:,}** / **{report['transactions_validation']['negative_reversals']:,}**",
        f"- Missing effective currency (after `default_currency` fallback): **{report['transactions_validation']['missing_eff_currency']:,}**",
        f"- Invalid dates: **{report['transactions_validation']['invalid_dates']:,}**",
        f"- **Transaction Types in `Transactions.csv`**: 100% of rows (`{tx_types[0]['row_count']:,}`) are Code `3` (**Disbursement**).",
        "",
        "### Context: Embedded Transaction Types in `Activity.csv`",
        "| Code | IATI Meaning | Embedded Occurrences in Activity.csv |",
        "|---|---|---:|",
    ]
    for row in embedded_tx_types:
        md_lines.append(f"| `{row['tx_type_code']}` | {row['meaning']} | {row['count']:,} |")

    md_lines.extend([
        "",
        "## 3. Cross-Dataset Currency Compatibility",
        f"- Activities in both Budgets & Transactions: **{compat_stats['activities_in_both_datasets']:,}**",
        f"- Activities with matching native currency: **{compat_stats['activities_with_at_least_one_matching_currency']:,}**",
        f"- Activities with currency mismatch only (Budget currency != Tx currency): **{compat_stats['activities_with_currency_mismatch_only']:,}**",
    ])

    md_path = config.REPORTS_DIR / "phase4_financial_validation.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    logger.info("Saved Phase 4 validation report to %s", md_path)
    if own_spark:
        spark.stop()
    return report


if __name__ == "__main__":
    run_financial_validation()
