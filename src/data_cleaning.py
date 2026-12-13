"""Phase 5: Data Cleaning, Standardization, Quarantine, and Parquet Persistence."""

import json
from datetime import datetime

from pyspark.sql import Window
from pyspark.sql import functions as F
from pyspark.sql.types import ArrayType, DoubleType, StringType

from src import config
from src.spark_session import create_spark_session, get_logger, read_csv_pruned, write_parquet

logger = get_logger("data_cleaning")


def _clean_str(col_name: str):
    """Strip UTF-8 BOMs, trim whitespace, and convert empty strings to NULL."""
    cleaned = F.trim(F.regexp_replace(F.col(col_name), "\ufeff", ""))
    return F.when(cleaned == "", F.lit(None).cast("string")).otherwise(cleaned)


def _split_unescaped_list(text):
    """Split IATI comma-separated narrative strings on unescaped commas and unescape '\\,'."""
    if not text:
        return []
    out = []
    cur = []
    escaped = False
    for ch in text:
        if escaped:
            cur.append(ch)
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == ",":
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur).strip())
    return out


_split_unescaped_udf = F.udf(_split_unescaped_list, ArrayType(StringType()))


def _clean_org_display_name(text):
    """Return the first unescaped narrative name for multilingual IATI org strings."""
    parts = _split_unescaped_list(text)
    for p in parts:
        if p:
            return p
    return None


_clean_org_name_udf = F.udf(_clean_org_display_name, StringType())


def _extract_in_country_pct(codes_str, pcts_str):
    """Extract India ('IN') allocation percentage; fall back to equal split if unspecified."""
    if not codes_str:
        return 100.0
    codes = [c.strip().upper() for c in codes_str.split(",") if c.strip()]
    if not codes:
        return 100.0
    if len(codes) == 1 and codes[0] == "IN":
        return 100.0
    pcts = [p.strip() for p in (pcts_str or "").split(",")]
    if len(pcts) == len(codes):
        for c, p in zip(codes, pcts):
            if c == "IN":
                try:
                    val = float(p)
                    if 0.0 <= val <= 100.0:
                        return val
                except ValueError:
                    pass
    if "IN" in codes:
        return round(100.0 / len(codes), 4)
    return 0.0


_extract_in_pct_udf = F.udf(_extract_in_country_pct, DoubleType())


def clean_activity_dataset(spark) -> dict:
    """Clean and deduplicate Activity.csv, extracting dates, country shares, and DAC sectors."""
    logger.info("Cleaning Activity.csv...")
    raw = read_csv_pruned(spark, config.ACTIVITY_CSV, config.ACTIVITY_PRUNED_COLS)
    raw_count = raw.count()

    std = (
        raw.withColumn("iati_identifier", _clean_str("iati_identifier"))
        .withColumn("reporting_org_ref", _clean_str("reporting_org_ref"))
        .withColumn("reporting_org_narrative_raw", _clean_str("reporting_org_narrative"))
        .withColumn("reporting_org_name", _clean_org_name_udf(_clean_str("reporting_org_narrative")))
        .withColumn("title_narrative", _clean_str("title_narrative"))
        .withColumn("default_currency", F.upper(_clean_str("default_currency")))
        .withColumn("activity_status_code", _clean_str("activity_status_code"))
        .withColumn("recipient_country_code", _clean_str("recipient_country_code"))
        .withColumn("recipient_country_percentage", _clean_str("recipient_country_percentage"))
        .withColumn("recipient_region_code", _clean_str("recipient_region_code"))
        .withColumn("recipient_region_narrative", _clean_str("recipient_region_narrative"))
        .withColumn("sector_vocabulary", _clean_str("sector_vocabulary"))
        .withColumn("sector_code", _clean_str("sector_code"))
        .withColumn("sector_percentage", _clean_str("sector_percentage"))
        .withColumn("sector_narrative", _clean_str("sector_narrative"))
        .withColumn("last_updated_ts", F.to_timestamp(F.substring(_clean_str("last_updated_datetime"), 1, 19), "yyyy-MM-dd'T'HH:mm:ss"))
        .withColumn("generated_ts", F.to_timestamp(F.substring(_clean_str("dataset_generated_datetime"), 1, 19), "yyyy-MM-dd'T'HH:mm:ss"))
    )

    # Deduplicate on iati_identifier keeping the latest snapshot
    w_dedup = Window.partitionBy("iati_identifier").orderBy(
        F.col("last_updated_ts").desc_nulls_last(),
        F.col("generated_ts").desc_nulls_last(),
    )
    ranked = std.withColumn("_rn", F.row_number().over(w_dedup))

    rejected_act = (
        ranked.filter((F.col("iati_identifier").isNull()) | (F.col("_rn") > 1))
        .withColumn(
            "rejection_reason",
            F.when(F.col("iati_identifier").isNull(), F.lit("MISSING_IDENTIFIER"))
            .otherwise(F.lit("SUPERSEDED_OR_DUPLICATE_ACTIVITY_ID")),
        )
        .drop("_rn")
    )
    rejected_count = write_parquet(rejected_act, config.REJECTED_DIR / "activity", num_partitions=2)

    valid = ranked.filter((F.col("iati_identifier").isNotNull()) & (F.col("_rn") == 1)).drop("_rn")

    # Extract activity dates (1=Planned Start, 2=Actual Start, 3=Planned End, 4=Actual End)
    date_zipped = valid.select(
        "iati_identifier",
        F.explode_outer(
            F.arrays_zip(
                F.split(F.coalesce("activity_date_type", F.lit("")), ","),
                F.split(F.coalesce("activity_date_iso_date", F.lit("")), ","),
            )
        ).alias("dz"),
    ).select(
        "iati_identifier",
        F.trim(F.col("dz.0")).alias("dtype"),
        F.to_date(F.substring(F.trim(F.col("dz.1")), 1, 10), "yyyy-MM-dd").alias("ddate"),
    )
    act_dates = date_zipped.groupBy("iati_identifier").agg(
        F.min(F.when(F.col("dtype") == "1", F.col("ddate"))).alias("planned_start_date"),
        F.min(F.when(F.col("dtype") == "2", F.col("ddate"))).alias("actual_start_date"),
        F.max(F.when(F.col("dtype") == "3", F.col("ddate"))).alias("planned_end_date"),
        F.max(F.when(F.col("dtype") == "4", F.col("ddate"))).alias("actual_end_date"),
    )

    # Extract normalized sectors (preferring OECD DAC vocab '1' to prevent cross-vocab double counting)
    sec_raw = valid.select(
        "iati_identifier",
        F.explode_outer(
            F.arrays_zip(
                F.split(F.coalesce("sector_vocabulary", F.lit("")), ","),
                F.split(F.coalesce("sector_code", F.lit("")), ","),
                F.split(F.coalesce("sector_percentage", F.lit("")), ","),
                _split_unescaped_udf(F.coalesce("sector_narrative", F.lit(""))),
            )
        ).alias("sz"),
    ).select(
        "iati_identifier",
        F.coalesce(F.nullif(F.trim(F.col("sz.0")), F.lit("")), F.lit("1")).alias("sector_vocabulary"),
        F.nullif(F.trim(F.col("sz.1")), F.lit("")).alias("sector_code"),
        F.expr("try_cast(trim(sz.`2`) as double)").alias("sector_pct"),
        F.nullif(F.trim(F.col("sz.3")), F.lit("")).alias("sector_narrative"),
    )

    has_dac = (
        sec_raw.groupBy("iati_identifier")
        .agg(
            F.max(
                F.when((F.col("sector_vocabulary") == "1") & F.col("sector_code").isNotNull(), 1).otherwise(0)
            ).alias("has_dac1")
        )
    )
    sec_filtered = (
        sec_raw.join(has_dac, "iati_identifier", "left")
        .filter(
            F.when(F.col("has_dac1") == 1, F.col("sector_vocabulary") == "1").otherwise(F.lit(True))
        )
        .withColumn("sector_code", F.coalesce("sector_code", F.lit("UNSPECIFIED")))
        .withColumn("sector_name", F.coalesce("sector_narrative", F.concat(F.lit("DAC-"), F.col("sector_code"))))
    )

    # Normalize sector weights per activity so sum(sector_weight) == 1.0
    w_sec_act = Window.partitionBy("iati_identifier")
    sec_weighted = (
        sec_filtered.withColumn("_pct_pos", F.when(F.col("sector_pct") > 0, F.col("sector_pct")).otherwise(F.lit(None)))
        .withColumn("_sum_pct", F.sum("_pct_pos").over(w_sec_act))
        .withColumn("_n_sec", F.count("*").over(w_sec_act))
        .withColumn(
            "sector_weight",
            F.when(F.col("_sum_pct") > 0, F.coalesce("_pct_pos", F.lit(0.0)) / F.col("_sum_pct"))
            .otherwise(F.lit(1.0) / F.col("_n_sec")),
        )
        .select(
            "iati_identifier",
            "sector_vocabulary",
            "sector_code",
            "sector_name",
            "sector_pct",
            "sector_weight",
            "has_dac1",
        )
    )
    sec_rows_written = write_parquet(sec_weighted, config.CLEAN_DIR / "activity_sectors", num_partitions=2)

    # Primary sector per activity (highest weight)
    w_prim_sec = Window.partitionBy("iati_identifier").orderBy(F.desc("sector_weight"), F.asc("sector_code"))
    prim_sec = (
        sec_weighted.withColumn("_rn", F.row_number().over(w_prim_sec))
        .filter("_rn == 1")
        .select(
            "iati_identifier",
            F.col("sector_code").alias("primary_sector_code"),
            F.col("sector_name").alias("primary_sector_name"),
            F.col("sector_vocabulary").alias("primary_sector_vocabulary"),
        )
    )

    # Normalized recipient countries bridge table
    ctry_raw = valid.select(
        "iati_identifier",
        F.explode_outer(
            F.arrays_zip(
                F.split(F.coalesce("recipient_country_code", F.lit("")), ","),
                F.split(F.coalesce("recipient_country_percentage", F.lit("")), ","),
            )
        ).alias("cz"),
    ).select(
        "iati_identifier",
        F.upper(F.nullif(F.trim(F.col("cz.0")), F.lit(""))).alias("country_code"),
        F.expr("try_cast(trim(cz.`1`) as double)").alias("country_pct"),
    ).filter("country_code is not null")

    w_ctry = Window.partitionBy("iati_identifier")
    ctry_weighted = (
        ctry_raw.withColumn("_pct_pos", F.when(F.col("country_pct") > 0, F.col("country_pct")).otherwise(F.lit(None)))
        .withColumn("_sum_pct", F.sum("_pct_pos").over(w_ctry))
        .withColumn("_n_ctry", F.count("*").over(w_ctry))
        .withColumn(
            "country_weight",
            F.when(F.col("_sum_pct") > 0, F.coalesce("_pct_pos", F.lit(0.0)) / F.col("_sum_pct"))
            .otherwise(F.lit(1.0) / F.col("_n_ctry")),
        )
        .select("iati_identifier", "country_code", "country_pct", "country_weight")
    )
    ctry_rows_written = write_parquet(ctry_weighted, config.CLEAN_DIR / "activity_countries", num_partitions=2)

    # Assemble clean Activity master table
    status_expr = F.col("activity_status_code")
    status_map = F.create_map([F.lit(x) for kv in config.IATI_ACTIVITY_STATUS.items() for x in kv])

    clean_act = (
        valid.join(act_dates, "iati_identifier", "left")
        .join(prim_sec, "iati_identifier", "left")
        .withColumn("activity_status_name", F.coalesce(status_map[status_expr], F.lit("Unknown")))
        .withColumn("country_count", F.size(F.split(F.coalesce("recipient_country_code", F.lit("")), ",")))
        .withColumn("is_multi_country", F.col("country_count") > 1)
        .withColumn("in_country_pct", _extract_in_pct_udf("recipient_country_code", "recipient_country_percentage"))
        .withColumn("in_country_weight", F.col("in_country_pct") / F.lit(100.0))
        .withColumn("start_delay_days", F.datediff("actual_start_date", "planned_start_date"))
        .withColumn("end_delay_days", F.datediff("actual_end_date", "planned_end_date"))
        .select(
            "iati_identifier",
            "title_narrative",
            "reporting_org_ref",
            "reporting_org_type",
            "reporting_org_name",
            "reporting_org_narrative_raw",
            "default_currency",
            "humanitarian",
            "hierarchy",
            "budget_not_provided",
            "activity_status_code",
            "activity_status_name",
            "activity_scope_code",
            "recipient_country_code",
            "country_count",
            "is_multi_country",
            "in_country_pct",
            "in_country_weight",
            "recipient_region_code",
            "recipient_region_narrative",
            "primary_sector_vocabulary",
            "primary_sector_code",
            "primary_sector_name",
            "planned_start_date",
            "actual_start_date",
            "planned_end_date",
            "actual_end_date",
            "start_delay_days",
            "end_delay_days",
            "last_updated_ts",
        )
    )
    clean_count = write_parquet(clean_act, config.CLEAN_DIR / "activity", num_partitions=2)

    return {
        "raw_rows": int(raw_count),
        "clean_rows": int(clean_count),
        "rejected_rows": int(rejected_count),
        "activity_sectors_rows": int(sec_rows_written),
        "activity_countries_rows": int(ctry_rows_written),
    }


def clean_budgets_dataset(spark) -> dict:
    """Clean Budgets.csv, quarantine invalid/duplicate/negative rows, and resolve type precedence."""
    logger.info("Cleaning Budgets.csv...")
    raw = read_csv_pruned(spark, config.BUDGETS_CSV, config.BUDGET_PRUNED_COLS)
    raw_count = raw.count()

    parsed = (
        raw.withColumn("iati_identifier", _clean_str("iati_identifier"))
        .withColumn("reporting_org_ref", _clean_str("reporting_org_ref"))
        .withColumn("budget_type", _clean_str("budget_type"))
        .withColumn("budget_status", _clean_str("budget_status"))
        .withColumn("budget_value_num", F.expr("try_cast(trim(budget_value) as double)"))
        .withColumn(
            "effective_currency",
            F.coalesce(
                F.upper(_clean_str("budget_value_currency")),
                F.upper(_clean_str("default_currency")),
            ),
        )
        .withColumn("period_start_date", F.to_date(F.substring(_clean_str("budget_period_start_iso_date"), 1, 10), "yyyy-MM-dd"))
        .withColumn("period_end_date", F.to_date(F.substring(_clean_str("budget_period_end_iso_date"), 1, 10), "yyyy-MM-dd"))
        .withColumn("value_date", F.to_date(F.substring(_clean_str("budget_value_value_date"), 1, 10), "yyyy-MM-dd"))
        .withColumn("budget_year", F.year("period_start_date"))
    )

    # Deduplicate identical budget rows
    w_dup = Window.partitionBy(
        "iati_identifier",
        "budget_type",
        "budget_status",
        "period_start_date",
        "period_end_date",
        "budget_value_num",
        "effective_currency",
    ).orderBy(F.col("value_date").desc_nulls_last())
    flagged = parsed.withColumn("_rn", F.row_number().over(w_dup)).withColumn(
        "rejection_reason",
        F.when(F.col("iati_identifier").isNull(), F.lit("MISSING_IDENTIFIER"))
        .when(F.col("budget_value_num").isNull(), F.lit("NON_NUMERIC_OR_MISSING_VALUE"))
        .when(F.col("effective_currency").isNull(), F.lit("MISSING_CURRENCY"))
        .when(F.col("period_start_date").isNull() | F.col("period_end_date").isNull(), F.lit("INVALID_OR_MISSING_DATE"))
        .when(F.col("period_end_date") < F.col("period_start_date"), F.lit("END_BEFORE_START"))
        .when(
            (F.col("budget_year") < config.MIN_VALID_BUDGET_YEAR)
            | (F.col("budget_year") > config.MAX_VALID_BUDGET_YEAR),
            F.lit("OUT_OF_RANGE_YEAR"),
        )
        .when(F.col("budget_value_num") < 0, F.lit("NEGATIVE_BUDGET_VALUE"))
        .when(F.col("_rn") > 1, F.lit("DUPLICATE_BUDGET_RECORD"))
        .otherwise(F.lit(None).cast("string")),
    )

    rejected = flagged.filter(F.col("rejection_reason").isNotNull()).drop("_rn")
    rej_breakdown = [
        r.asDict()
        for r in rejected.groupBy("rejection_reason").count().orderBy(F.desc("count")).collect()
    ]
    rejected_count = write_parquet(rejected, config.REJECTED_DIR / "budgets", num_partitions=2)

    valid = flagged.filter(F.col("rejection_reason").isNull()).drop("_rn", "rejection_reason")

    # Resolve Original (1) vs Revised (2) precedence per (iati_identifier, start, end, currency)
    w_rev = Window.partitionBy("iati_identifier", "period_start_date", "period_end_date", "effective_currency")
    btype_map = F.create_map([F.lit(x) for kv in config.IATI_BUDGET_TYPE.items() for x in kv])
    bstatus_map = F.create_map([F.lit(x) for kv in config.IATI_BUDGET_STATUS.items() for x in kv])

    clean = (
        valid.withColumn("_has_revised", F.max(F.when(F.col("budget_type") == "2", 1).otherwise(0)).over(w_rev))
        .withColumn("is_superseded_original", (F.col("budget_type") == "1") & (F.col("_has_revised") == 1))
        .withColumn("is_effective_budget", ~F.col("is_superseded_original"))
        .withColumn("effective_budget_amount", F.when(F.col("is_effective_budget"), F.col("budget_value_num")).otherwise(F.lit(0.0)))
        .withColumn("budget_type_name", F.coalesce(btype_map[F.col("budget_type")], F.lit("Unspecified")))
        .withColumn("budget_status_name", F.coalesce(bstatus_map[F.col("budget_status")], F.lit("Unspecified")))
        .withColumn("period_days", F.datediff("period_end_date", "period_start_date") + F.lit(1))
        .withColumn("is_zero_budget", F.col("budget_value_num") == 0.0)
        .withColumn(
            "in_aligned_window",
            (F.col("budget_year") >= config.ALIGNED_START_YEAR) & (F.col("budget_year") <= config.ALIGNED_END_YEAR),
        )
        .drop("_has_revised")
    )
    clean_count = write_parquet(clean, config.CLEAN_DIR / "budgets", num_partitions=4)
    superseded_count = clean.filter(F.col("is_superseded_original")).count()

    return {
        "raw_rows": int(raw_count),
        "clean_rows": int(clean_count),
        "superseded_original_rows": int(superseded_count),
        "effective_budget_rows": int(clean_count - superseded_count),
        "rejected_rows": int(rejected_count),
        "rejection_breakdown": rej_breakdown,
    }


def clean_transactions_dataset(spark) -> dict:
    """Clean Transactions.csv, quarantine exact duplicate/invalid rows, and preserve reversals."""
    logger.info("Cleaning Transactions.csv...")
    raw = read_csv_pruned(spark, config.TRANSACTIONS_CSV, config.TRANSACTION_PRUNED_COLS)
    raw_count = raw.count()

    parsed = (
        raw.withColumn("iati_identifier", _clean_str("iati_identifier"))
        .withColumn("reporting_org_ref", _clean_str("reporting_org_ref"))
        .withColumn("transaction_ref", _clean_str("transaction_ref"))
        .withColumn("tx_type_code", _clean_str("transaction_transaction_type_code"))
        .withColumn("tx_value_num", F.expr("try_cast(trim(transaction_value) as double)"))
        .withColumn(
            "effective_currency",
            F.coalesce(
                F.upper(_clean_str("transaction_value_currency")),
                F.upper(_clean_str("default_currency")),
            ),
        )
        .withColumn("tx_date", F.to_date(F.substring(_clean_str("transaction_transaction_date_iso_date"), 1, 10), "yyyy-MM-dd"))
        .withColumn("tx_value_date", F.to_date(F.substring(_clean_str("transaction_value_value_date"), 1, 10), "yyyy-MM-dd"))
        .withColumn("tx_year", F.year("tx_date"))
        .withColumn("provider_org_ref", _clean_str("transaction_provider_org_ref"))
        .withColumn("provider_org_name", _clean_org_name_udf(_clean_str("transaction_provider_org_narrative")))
        .withColumn("receiver_org_ref", _clean_str("transaction_receiver_org_ref"))
        .withColumn("receiver_org_name", _clean_org_name_udf(_clean_str("transaction_receiver_org_narrative")))
        .withColumn("tx_description", _clean_str("transaction_description_narrative"))
    )

    # Conservative exact-duplicate check including description & provider/receiver narratives
    dedup_cols = [
        "iati_identifier",
        "transaction_ref",
        "tx_type_code",
        "tx_date",
        "tx_value_num",
        "effective_currency",
        "provider_org_ref",
        "provider_org_name",
        "receiver_org_ref",
        "receiver_org_name",
        "tx_description",
        "transaction_flow_type_code",
        "transaction_finance_type_code",
        "transaction_aid_type_code",
    ]
    w_dup = Window.partitionBy(*[F.coalesce(F.col(c).cast("string"), F.lit("__NULL__")) for c in dedup_cols]).orderBy(
        F.col("tx_value_date").desc_nulls_last()
    )

    flagged = parsed.withColumn("_rn", F.row_number().over(w_dup)).withColumn(
        "rejection_reason",
        F.when(F.col("iati_identifier").isNull(), F.lit("MISSING_IDENTIFIER"))
        .when(F.col("tx_value_num").isNull(), F.lit("NON_NUMERIC_OR_MISSING_VALUE"))
        .when(F.col("effective_currency").isNull(), F.lit("MISSING_CURRENCY"))
        .when(F.col("tx_date").isNull(), F.lit("INVALID_OR_MISSING_DATE"))
        .when(F.col("_rn") > 1, F.lit("EXACT_DUPLICATE_TRANSACTION"))
        .otherwise(F.lit(None).cast("string")),
    )

    rejected = flagged.filter(F.col("rejection_reason").isNotNull()).drop("_rn")
    rej_breakdown = [
        r.asDict()
        for r in rejected.groupBy("rejection_reason").count().orderBy(F.desc("count")).collect()
    ]
    rejected_count = write_parquet(rejected, config.REJECTED_DIR / "transactions", num_partitions=2)

    valid = flagged.filter(F.col("rejection_reason").isNull()).drop("_rn", "rejection_reason")
    ttype_map = F.create_map([F.lit(x) for kv in config.IATI_TRANSACTION_TYPE.items() for x in kv])

    clean = (
        valid.withColumn("tx_type_name", F.coalesce(ttype_map[F.col("tx_type_code")], F.lit("Unknown")))
        .withColumn("is_reversal", F.col("tx_value_num") < 0)
        .withColumn("is_zero_tx", F.col("tx_value_num") == 0.0)
        .withColumn("is_disbursement", F.col("tx_type_code") == "3")
        .withColumn("gross_disbursement", F.when((F.col("tx_type_code") == "3") & (F.col("tx_value_num") > 0), F.col("tx_value_num")).otherwise(F.lit(0.0)))
        .withColumn("net_disbursement", F.when(F.col("tx_type_code") == "3", F.col("tx_value_num")).otherwise(F.lit(0.0)))
    )
    clean_count = write_parquet(clean, config.CLEAN_DIR / "transactions", num_partitions=4)

    return {
        "raw_rows": int(raw_count),
        "clean_rows": int(clean_count),
        "rejected_rows": int(rejected_count),
        "rejection_breakdown": rej_breakdown,
    }


def run_cleaning_pipeline(spark=None) -> dict:
    """Execute Phase 5 cleaning across all three datasets and write audit report."""
    own_spark = spark is None
    if own_spark:
        spark = create_spark_session("BDA495-Phase5-Cleaning")

    act_res = clean_activity_dataset(spark)
    bud_res = clean_budgets_dataset(spark)
    tx_res = clean_transactions_dataset(spark)

    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "activity": act_res,
        "budgets": bud_res,
        "transactions": tx_res,
    }

    with open(config.REPORTS_DIR / "phase5_cleaning_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    md = [
        "# Phase 5: Data Cleaning & Quarantine Report",
        "",
        f"Generated: {report['generated_at']}",
        "",
        "## Summary Table",
        "| Dataset | Raw Rows | Clean Rows Written | Rejected Rows Quarantined | Notes |",
        "|---|---:|---:|---:|---|",
        f"| **Activity** | {act_res['raw_rows']:,} | {act_res['clean_rows']:,} | {act_res['rejected_rows']:,} | Deduplicated keeping latest `last_updated_datetime`; normalized sectors ({act_res['activity_sectors_rows']:,} rows) & countries ({act_res['activity_countries_rows']:,} rows) |",
        f"| **Budgets** | {bud_res['raw_rows']:,} | {bud_res['clean_rows']:,} | {bud_res['rejected_rows']:,} | {bud_res['effective_budget_rows']:,} effective budget rows + {bud_res['superseded_original_rows']:,} superseded Original rows flagged |",
        f"| **Transactions** | {tx_res['raw_rows']:,} | {tx_res['clean_rows']:,} | {tx_res['rejected_rows']:,} | Preserves accounting reversals (`<0`) with `is_reversal=true`; computes `gross_disbursement` & `net_disbursement` |",
        "",
        "## Quarantine Breakdown",
        "```json",
        json.dumps({"budgets_rejected": bud_res["rejection_breakdown"], "transactions_rejected": tx_res["rejection_breakdown"]}, indent=2),
        "```",
    ]
    with open(config.REPORTS_DIR / "phase5_cleaning_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    logger.info("Phase 5 cleaning complete.")
    if own_spark:
        spark.stop()
    return report


if __name__ == "__main__":
    run_cleaning_pipeline()
