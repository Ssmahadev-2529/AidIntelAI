"""PySpark Subnational Geocoded Projects & IATI Flow Separation Engine.

Extracts verified IATI subnational coordinate pins (`location_point_pos`,
`location_name_narrative`) and strictly separates embedded IATI financial flow
types from `Activity.csv`:
  - Commitments: tx_type_code IN ('2' Outgoing Commitment, '11' Incoming Commitment)
  - Disbursements: tx_type_code == '3'
  - Actual Expenditures: tx_type_code == '4'

Writes lightweight Parquet/CSV Gold artifacts under `output/geospatial_subnational/`
without modifying original datasets or breaking existing budget/transaction tables.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

from pyspark.sql import functions as F
from pyspark.sql.types import ArrayType, DoubleType, IntegerType, StringType, StructField, StructType

from src import config
from src.spark_session import create_spark_session, get_logger, read_parquet, write_parquet

logger = get_logger("geospatial_subnational")
GEO_OUT_DIR = config.OUTPUT_DIR / "geospatial_subnational"


def _split_unescaped(text: str) -> List[str]:
    if not text:
        return []
    out: List[str] = []
    cur: List[str] = []
    esc = False
    for ch in text:
        if esc:
            cur.append(ch)
            esc = False
        elif ch == "\\":
            esc = True
        elif ch == ",":
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur).strip())
    return out


_GEO_ROW_SCHEMA = ArrayType(
    StructType([
        StructField("location_index", IntegerType(), False),
        StructField("location_name", StringType(), False),
        StructField("lat", DoubleType(), False),
        StructField("lon", DoubleType(), False),
    ])
)


def _extract_geo_points(pos_str: str, names_str: str):
    if not pos_str:
        return []
    pts = [p.strip() for p in pos_str.split(",") if p.strip()]
    names = _split_unescaped(names_str or "")
    out = []
    for idx, p in enumerate(pts):
        toks = p.split()
        if len(toks) != 2:
            continue
        try:
            lat, lon = float(toks[0]), float(toks[1])
        except ValueError:
            continue
        if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
            continue
        if lat == 0.0 and lon == 0.0:
            continue
        nm = names[idx] if idx < len(names) and names[idx] else f"Site #{idx + 1}"
        out.append((idx, nm[:120], round(lat, 5), round(lon, 5)))
    return out


_TX_ROW_SCHEMA = ArrayType(
    StructType([
        StructField("tx_type_code", StringType(), False),
        StructField("currency", StringType(), False),
        StructField("year", IntegerType(), True),
        StructField("amount", DoubleType(), False),
    ])
)


def _extract_separated_tx(types_str: str, vals_str: str, ccys_str: str, dates_str: str, default_ccy: str):
    if not types_str or not vals_str:
        return []
    types = [t.strip() for t in types_str.split(",")]
    vals = [v.strip() for v in vals_str.split(",")]
    ccys = [c.strip().upper() for c in (ccys_str or "").split(",")] if ccys_str else []
    dates = [d.strip() for d in (dates_str or "").split(",")] if dates_str else []
    def_c = (default_ccy or "").strip().upper() or "UNK"
    n = min(len(types), len(vals))
    out = []
    for i in range(n):
        t = types[i]
        if t not in ("2", "3", "4", "11"):
            continue
        try:
            amt = float(vals[i])
        except ValueError:
            continue
        ccy = ccys[i] if i < len(ccys) and ccys[i] else def_c
        yr = None
        if i < len(dates) and len(dates[i]) >= 4:
            try:
                y = int(dates[i][:4])
                if 1990 <= y <= 2055:
                    yr = y
            except ValueError:
                pass
        out.append((t, ccy, yr, amt))
    return out


def run_geospatial_subnational_pipeline(spark=None) -> Dict[str, Any]:
    GEO_OUT_DIR.mkdir(parents=True, exist_ok=True)
    own_spark = spark is None
    if own_spark:
        spark = create_spark_session("BDA495-GeospatialSubnational")

    extract_geo_udf = F.udf(_extract_geo_points, _GEO_ROW_SCHEMA)
    extract_tx_udf = F.udf(_extract_separated_tx, _TX_ROW_SCHEMA)

    clean_act = read_parquet(spark, config.CLEAN_DIR / "activity").select(
        "iati_identifier",
        "title_narrative",
        "reporting_org_ref",
        "reporting_org_name",
        "activity_status_name",
        "primary_sector_code",
        "primary_sector_name",
        "primary_sector_vocabulary",
        "default_currency",
    )

    cols_raw = [
        "iati_identifier",
        "default_currency",
        "location_point_pos",
        "location_name_narrative",
        "transaction_transaction_type_code",
        "transaction_value",
        "transaction_value_currency",
        "transaction_transaction_date_iso_date",
    ]
    raw_df = (
        spark.read.option("header", "true")
        .option("multiLine", "false")
        .option("quote", '"')
        .option("escape", '"')
        .option("mode", "PERMISSIVE")
        .csv(str(config.ACTIVITY_CSV))
        .select(*cols_raw)
        .withColumn("iati_identifier", F.trim("iati_identifier"))
        .dropDuplicates(["iati_identifier"])
    )

    # 1. Separate Commitments (2, 11), Disbursements (3), Expenditures (4)
    fx_path = config.BASE_DIR / "data" / "fx_rates_wdi.csv"
    fx_df = (
        spark.read.option("header", "true")
        .csv(str(fx_path))
        .select(
            F.upper(F.trim("currency")).alias("currency"),
            F.col("year").cast("int").alias("year"),
            F.col("usd_per_unit").cast("double").alias("usd_per_unit"),
        )
    )

    tx_exploded = (
        raw_df.withColumn(
            "tx_arr",
            extract_tx_udf(
                F.col("transaction_transaction_type_code"),
                F.col("transaction_value"),
                F.col("transaction_value_currency"),
                F.col("transaction_transaction_date_iso_date"),
                F.col("default_currency"),
            ),
        )
        .select("iati_identifier", F.explode("tx_arr").alias("tx"))
        .select(
            "iati_identifier",
            F.col("tx.tx_type_code").alias("tx_type_code"),
            F.col("tx.currency").alias("currency"),
            F.col("tx.year").alias("year"),
            F.col("tx.amount").alias("amount"),
        )
        .join(F.broadcast(fx_df), ["currency", "year"], "left")
        .withColumn("amount_usd", F.when(F.col("usd_per_unit") > 0, F.col("amount") * F.col("usd_per_unit")).otherwise(F.lit(None)))
    )

    flow_summary_by_currency = (
        tx_exploded.withColumn(
            "flow_category",
            F.when(F.col("tx_type_code").isin("2", "11"), F.lit("Commitment (Types 2 & 11)"))
            .when(F.col("tx_type_code") == "3", F.lit("Disbursement (Type 3)"))
            .when(F.col("tx_type_code") == "4", F.lit("Actual Expenditure (Type 4)"))
            .otherwise(F.lit("Other")),
        )
        .groupBy("flow_category", "currency")
        .agg(
            F.count("*").alias("transaction_rows"),
            F.countDistinct("iati_identifier").alias("activity_count"),
            F.round(F.sum("amount"), 2).alias("native_amount"),
            F.round(F.sum("amount_usd"), 2).alias("fx_converted_usd"),
        )
        .orderBy("flow_category", F.desc("fx_converted_usd"))
    )
    rows_flow_ccy = write_parquet(flow_summary_by_currency, GEO_OUT_DIR / "flow_separation_by_currency", num_partitions=1)
    flow_summary_by_currency.toPandas().to_csv(GEO_OUT_DIR / "flow_separation_by_currency.csv", index=False, encoding="utf-8")

    act_flow_usd = (
        tx_exploded.groupBy("iati_identifier")
        .agg(
            F.round(F.sum(F.when(F.col("tx_type_code").isin("2", "11"), F.coalesce("amount_usd", F.lit(0.0))).otherwise(0.0)), 2).alias("commitments_usd"),
            F.round(F.sum(F.when(F.col("tx_type_code") == "3", F.coalesce("amount_usd", F.lit(0.0))).otherwise(0.0)), 2).alias("disbursements_usd"),
            F.round(F.sum(F.when(F.col("tx_type_code") == "4", F.coalesce("amount_usd", F.lit(0.0))).otherwise(0.0)), 2).alias("expenditures_usd"),
        )
    )

    # 2. Explode verified subnational coordinates per activity
    geo_pins = (
        raw_df.withColumn("pts", extract_geo_udf(F.col("location_point_pos"), F.col("location_name_narrative")))
        .filter(F.size("pts") > 0)
        .withColumn("site_count", F.size("pts"))
        .select("iati_identifier", "site_count", F.explode("pts").alias("pt"))
        .select(
            "iati_identifier",
            "site_count",
            F.col("pt.location_index").alias("location_index"),
            F.col("pt.location_name").alias("location_name"),
            F.col("pt.lat").alias("lat"),
            F.col("pt.lon").alias("lon"),
        )
        .join(clean_act, "iati_identifier", "inner")
        .join(act_flow_usd, "iati_identifier", "left")
        .fillna(0.0, subset=["commitments_usd", "disbursements_usd", "expenditures_usd"])
        .withColumn("site_disbursement_share_usd", F.round(F.col("disbursements_usd") / F.col("site_count"), 2))
    )

    rows_pins = write_parquet(geo_pins, GEO_OUT_DIR / "subnational_project_locations", num_partitions=1)

    # Aggregate clustered hotspot locations (rounded ~0.1 deg grid / city clusters for lightweight interactive map overlay)
    site_clusters = (
        geo_pins.withColumn("lat_grid", F.round("lat", 1))
        .withColumn("lon_grid", F.round("lon", 1))
        .groupBy("lat_grid", "lon_grid")
        .agg(
            F.first("location_name").alias("representative_location"),
            F.count("*").alias("pin_count"),
            F.countDistinct("iati_identifier").alias("activity_count"),
            F.countDistinct("reporting_org_ref").alias("donor_count"),
            F.first("primary_sector_name").alias("top_sector"),
            F.first("reporting_org_name").alias("sample_donor"),
            F.round(F.sum("site_disbursement_share_usd"), 2).alias("estimated_site_disbursement_usd"),
        )
        .orderBy(F.desc("activity_count"), F.desc("estimated_site_disbursement_usd"))
    )
    rows_clusters = write_parquet(site_clusters, GEO_OUT_DIR / "subnational_location_clusters", num_partitions=1)
    site_clusters.toPandas().to_csv(GEO_OUT_DIR / "subnational_location_clusters.csv", index=False, encoding="utf-8")

    summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source": "IATI Activity.csv subnational location_point_pos & embedded IATI transactions (types 2,3,4,11)",
        "geocoded_activities": int(geo_pins.select("iati_identifier").distinct().count()),
        "total_subnational_pins": int(rows_pins),
        "spatial_clusters": int(rows_clusters),
        "flow_currency_rows": int(rows_flow_ccy),
    }
    (GEO_OUT_DIR / "subnational_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if own_spark:
        spark.stop()
    return summary


if __name__ == "__main__":
    print(json.dumps(run_geospatial_subnational_pipeline(), indent=2))
