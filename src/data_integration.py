"""Phase 6: Anti-Double-Counting Data Integration and Source Reconciliation."""

import json
from datetime import datetime

from pyspark.sql import functions as F

from src import config
from src.spark_session import create_spark_session, get_logger, read_parquet, write_parquet

logger = get_logger("data_integration")


def run_integration_pipeline(spark=None) -> dict:
    """
    Integrate cleaned Activity, Budgets, and Transactions without Cartesian fan-out.

    Budgets and Transactions are independently aggregated to (iati_identifier, currency, year)
    prior to joining with deduplicated Activity master records.
    """
    own_spark = spark is None
    if own_spark:
        spark = create_spark_session("BDA495-Phase6-Integration")

    logger.info("Loading cleaned Parquet datasets...")
    act = read_parquet(spark, config.CLEAN_DIR / "activity")
    bud = read_parquet(spark, config.CLEAN_DIR / "budgets")
    tx = read_parquet(spark, config.CLEAN_DIR / "transactions")

    # 1. Independent Budget aggregation at (iati_identifier, currency, year)
    bud_agg = bud.groupBy(
        "iati_identifier",
        F.col("effective_currency").alias("currency"),
        F.col("budget_year").alias("year"),
    ).agg(
        F.sum("effective_budget_amount").alias("effective_budget_amount"),
        F.sum(F.when(F.col("budget_type") == "1", F.col("budget_value_num")).otherwise(0.0)).alias("original_budget_amount"),
        F.sum(F.when(F.col("budget_type") == "2", F.col("budget_value_num")).otherwise(0.0)).alias("revised_budget_amount"),
        F.sum(F.when(F.col("is_effective_budget"), 1).otherwise(0)).alias("effective_budget_rows"),
        F.sum(F.when(F.col("is_superseded_original"), 1).otherwise(0)).alias("superseded_original_rows"),
        F.sum(F.when(F.col("is_zero_budget") & F.col("is_effective_budget"), 1).otherwise(0)).alias("zero_budget_rows"),
    )
    bud_agg_rows = write_parquet(bud_agg, config.INTEGRATED_DIR / "budget_activity_currency_year", num_partitions=4)

    # 2. Independent Transaction aggregation at (iati_identifier, currency, year)
    tx_agg = tx.groupBy(
        "iati_identifier",
        F.col("effective_currency").alias("currency"),
        F.col("tx_year").alias("year"),
    ).agg(
        F.sum("net_disbursement").alias("net_disbursement_amount"),
        F.sum("gross_disbursement").alias("gross_disbursement_amount"),
        F.sum(F.when(F.col("is_reversal"), F.col("tx_value_num")).otherwise(0.0)).alias("reversal_amount"),
        F.count("*").alias("tx_count"),
        F.sum(F.when(F.col("is_reversal"), 1).otherwise(0)).alias("reversal_count"),
        F.sum(F.when(F.col("is_zero_tx"), 1).otherwise(0)).alias("zero_tx_count"),
    )
    tx_agg_rows = write_parquet(tx_agg, config.INTEGRATED_DIR / "tx_activity_currency_year", num_partitions=4)

    # 3. Full outer join on (iati_identifier, currency, year) + left join deduplicated Activity
    fact_cy = (
        bud_agg.alias("b")
        .join(tx_agg.alias("t"), ["iati_identifier", "currency", "year"], "full_outer")
        .fillna(
            0.0,
            subset=[
                "effective_budget_amount",
                "original_budget_amount",
                "revised_budget_amount",
                "net_disbursement_amount",
                "gross_disbursement_amount",
                "reversal_amount",
            ],
        )
        .fillna(
            0,
            subset=[
                "effective_budget_rows",
                "superseded_original_rows",
                "zero_budget_rows",
                "tx_count",
                "reversal_count",
                "zero_tx_count",
            ],
        )
        .withColumn("has_budget_in_cell", F.col("effective_budget_rows") + F.col("superseded_original_rows") > 0)
        .withColumn("has_tx_in_cell", F.col("tx_count") > 0)
        .withColumn(
            "in_aligned_window",
            (F.col("year") >= config.ALIGNED_START_YEAR) & (F.col("year") <= config.ALIGNED_END_YEAR),
        )
        .join(
            act.select(
                "iati_identifier",
                "title_narrative",
                "reporting_org_ref",
                "reporting_org_name",
                "activity_status_code",
                "activity_status_name",
                "recipient_country_code",
                "country_count",
                "is_multi_country",
                "in_country_pct",
                "in_country_weight",
                "primary_sector_vocabulary",
                "primary_sector_code",
                "primary_sector_name",
                "planned_start_date",
                "actual_start_date",
                "planned_end_date",
                "actual_end_date",
                "start_delay_days",
                "end_delay_days",
            ),
            "iati_identifier",
            "left",
        )
        .withColumn("effective_budget_in_weighted", F.col("effective_budget_amount") * F.coalesce("in_country_weight", F.lit(1.0)))
        .withColumn("net_disbursement_in_weighted", F.col("net_disbursement_amount") * F.coalesce("in_country_weight", F.lit(1.0)))
    )
    fact_rows = write_parquet(fact_cy, config.INTEGRATED_DIR / "activity_currency_year_fact", num_partitions=4)

    # 4. Activity-Currency Summary (with aligned 2015-2026 comparability classification)
    any_bud_ids = bud.select("iati_identifier").distinct().withColumn("activity_has_any_budget", F.lit(True))

    act_curr_summary = (
        fact_cy.groupBy(
            "iati_identifier",
            "currency",
            "title_narrative",
            "reporting_org_ref",
            "reporting_org_name",
            "activity_status_code",
            "activity_status_name",
            "recipient_country_code",
            "country_count",
            "is_multi_country",
            "in_country_pct",
            "in_country_weight",
            "primary_sector_code",
            "primary_sector_name",
            "planned_start_date",
            "actual_start_date",
            "planned_end_date",
            "actual_end_date",
            "start_delay_days",
            "end_delay_days",
        )
        .agg(
            F.sum("effective_budget_amount").alias("total_effective_budget_all_years"),
            F.sum(F.when(F.col("in_aligned_window"), F.col("effective_budget_amount")).otherwise(0.0)).alias("aligned_budget_2015_2026"),
            F.sum(F.when(F.col("year") < config.ALIGNED_START_YEAR, F.col("effective_budget_amount")).otherwise(0.0)).alias("pre_2015_budget"),
            F.sum(F.when(F.col("year") > config.ALIGNED_END_YEAR, F.col("effective_budget_amount")).otherwise(0.0)).alias("post_2026_budget"),
            F.sum(F.when(F.col("in_aligned_window"), F.col("original_budget_amount")).otherwise(0.0)).alias("original_budget_2015_2026"),
            F.sum(F.when(F.col("in_aligned_window"), F.col("revised_budget_amount")).otherwise(0.0)).alias("revised_budget_2015_2026"),
            F.sum("net_disbursement_amount").alias("net_disbursement_2015_2026"),
            F.sum("gross_disbursement_amount").alias("gross_disbursement_2015_2026"),
            F.sum("reversal_amount").alias("reversal_amount_2015_2026"),
            F.sum("effective_budget_rows").alias("effective_budget_rows"),
            F.sum("superseded_original_rows").alias("superseded_original_rows"),
            F.sum("tx_count").alias("tx_count"),
            F.sum("reversal_count").alias("reversal_count"),
        )
        .join(any_bud_ids, "iati_identifier", "left")
        .fillna(False, subset=["activity_has_any_budget"])
        .withColumn(
            "comparability_status",
            F.when(F.col("aligned_budget_2015_2026") > 0, F.lit("ALIGNED_COMPARABLE"))
            .when(
                (F.col("total_effective_budget_all_years") > 0) & (F.col("tx_count") == 0),
                F.lit("BUDGET_OUTSIDE_TX_WINDOW"),
            )
            .when(
                (F.col("total_effective_budget_all_years") > 0) & (F.col("tx_count") > 0),
                F.lit("ZERO_ALIGNED_BUDGET_WITH_TX"),
            )
            .when(
                (F.col("effective_budget_rows") + F.col("superseded_original_rows") > 0),
                F.lit("ZERO_VALUE_BUDGET_ONLY"),
            )
            .when(F.col("activity_has_any_budget"), F.lit("CURRENCY_MISMATCH_UNBUDGETED_CCY"))
            .otherwise(F.lit("UNBUDGETED_DISBURSEMENT")),
        )
        .withColumn(
            "aligned_funding_gap",
            F.when(
                F.col("comparability_status") == "ALIGNED_COMPARABLE",
                F.col("aligned_budget_2015_2026") - F.col("net_disbursement_2015_2026"),
            ).otherwise(F.lit(None).cast("double")),
        )
        .withColumn(
            "aligned_utilization_pct",
            F.when(
                (F.col("comparability_status") == "ALIGNED_COMPARABLE") & (F.col("aligned_budget_2015_2026") > 0),
                (F.col("net_disbursement_2015_2026") / F.col("aligned_budget_2015_2026")) * F.lit(100.0),
            ).otherwise(F.lit(None).cast("double")),
        )
        .withColumn("aligned_budget_in_weighted", F.col("aligned_budget_2015_2026") * F.coalesce("in_country_weight", F.lit(1.0)))
        .withColumn("net_disbursement_in_weighted", F.col("net_disbursement_2015_2026") * F.coalesce("in_country_weight", F.lit(1.0)))
    )
    summary_rows = write_parquet(act_curr_summary, config.INTEGRATED_DIR / "activity_currency_summary", num_partitions=4)

    # 5. Reconcile integrated totals against cleaned sources per currency
    src_bud_tot = {
        r["currency"]: float(r["amt"] or 0.0)
        for r in bud.groupBy(F.col("effective_currency").alias("currency"))
        .agg(F.sum("effective_budget_amount").alias("amt"))
        .collect()
    }
    int_bud_tot = {
        r["currency"]: float(r["amt"] or 0.0)
        for r in act_curr_summary.groupBy("currency")
        .agg(F.sum("total_effective_budget_all_years").alias("amt"))
        .collect()
    }
    src_tx_tot = {
        r["currency"]: float(r["amt"] or 0.0)
        for r in tx.groupBy(F.col("effective_currency").alias("currency"))
        .agg(F.sum("net_disbursement").alias("amt"))
        .collect()
    }
    int_tx_tot = {
        r["currency"]: float(r["amt"] or 0.0)
        for r in act_curr_summary.groupBy("currency")
        .agg(F.sum("net_disbursement_2015_2026").alias("amt"))
        .collect()
    }

    all_ccy = sorted(set(src_bud_tot) | set(int_bud_tot) | set(src_tx_tot) | set(int_tx_tot))
    reconciliation = []
    max_bud_diff = 0.0
    max_tx_diff = 0.0
    for ccy in all_ccy:
        sb = src_bud_tot.get(ccy, 0.0)
        ib = int_bud_tot.get(ccy, 0.0)
        st = src_tx_tot.get(ccy, 0.0)
        it = int_tx_tot.get(ccy, 0.0)
        bd = abs(sb - ib)
        td = abs(st - it)
        max_bud_diff = max(max_bud_diff, bd)
        max_tx_diff = max(max_tx_diff, td)
        reconciliation.append(
            {
                "currency": ccy,
                "source_clean_budget": sb,
                "integrated_budget": ib,
                "budget_abs_diff": bd,
                "source_clean_net_disbursement": st,
                "integrated_net_disbursement": it,
                "tx_abs_diff": td,
            }
        )

    comp_counts = [
        r.asDict()
        for r in act_curr_summary.groupBy("comparability_status").count().orderBy(F.desc("count")).collect()
    ]

    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "row_counts": {
            "budget_activity_currency_year": int(bud_agg_rows),
            "tx_activity_currency_year": int(tx_agg_rows),
            "activity_currency_year_fact": int(fact_rows),
            "activity_currency_summary": int(summary_rows),
        },
        "comparability_status_breakdown": comp_counts,
        "max_budget_reconciliation_diff": max_bud_diff,
        "max_tx_reconciliation_diff": max_tx_diff,
        "reconciliation_passed": (max_bud_diff < 1e-4) and (max_tx_diff < 1e-4),
        "currency_reconciliation": reconciliation,
    }

    with open(config.REPORTS_DIR / "phase6_reconciliation.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    md = [
        "# Phase 6: Data Integration & Source Reconciliation Report",
        "",
        f"Generated: {report['generated_at']}",
        "",
        f"- **Reconciliation Status**: **{'PASSED' if report['reconciliation_passed'] else 'FAILED'}** "
        f"(max budget diff = `{max_bud_diff:.6e}`, max tx diff = `{max_tx_diff:.6e}`)",
        "",
        "## Integrated Table Row Counts",
        f"- `budget_activity_currency_year`: **{bud_agg_rows:,}**",
        f"- `tx_activity_currency_year`: **{tx_agg_rows:,}**",
        f"- `activity_currency_year_fact`: **{fact_rows:,}**",
        f"- `activity_currency_summary`: **{summary_rows:,}**",
        "",
        "## Comparability Status Breakdown (Activity-Currency Grain)",
        "| Status | Activity-Currency Pairs |",
        "|---|---:|",
    ]
    for row in comp_counts:
        md.append(f"| `{row['comparability_status']}` | {row['count']:,} |")

    md.extend([
        "",
        "## Currency-Level Source vs. Integrated Reconciliation",
        "| Currency | Clean Source Budget | Integrated Budget | Diff | Clean Source Net Tx | Integrated Net Tx | Diff |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for r in reconciliation:
        md.append(
            f"| {r['currency']} | {r['source_clean_budget']:,.2f} | {r['integrated_budget']:,.2f} | "
            f"{r['budget_abs_diff']:.4f} | {r['source_clean_net_disbursement']:,.2f} | "
            f"{r['integrated_net_disbursement']:,.2f} | {r['tx_abs_diff']:.4f} |"
        )

    with open(config.REPORTS_DIR / "phase6_reconciliation.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    logger.info("Phase 6 integration complete. Reconciliation passed=%s", report["reconciliation_passed"])
    if own_spark:
        spark.stop()
    return report


if __name__ == "__main__":
    run_integration_pipeline()
