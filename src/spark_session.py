"""SparkSession factory, logging setup, and Windows-safe Parquet/CSV I/O helpers."""

import glob
import logging
import os
import shutil
import sys
import uuid
from pathlib import Path
from typing import Iterable

from src import config


def configure_windows_spark_env() -> None:
    """Configure environment variables required for PySpark on Windows 11."""
    if os.path.isdir(config.JAVA_HOME):
        os.environ["JAVA_HOME"] = config.JAVA_HOME
    # Unset invalid HADOOP_HOME when winutils.exe is absent to prevent launcher failures
    hadoop_home = os.environ.get("HADOOP_HOME", "")
    if hadoop_home and not os.path.isfile(os.path.join(hadoop_home, "bin", "winutils.exe")):
        os.environ.pop("HADOOP_HOME", None)
    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable


def get_logger(name: str, log_file: str = "pipeline.log") -> logging.Logger:
    """Return a configured file + console logger under logs/."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    fh = logging.FileHandler(config.LOGS_DIR / log_file, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger


def create_spark_session(app_name: str = "BDA495-IATI-Analytics"):
    """Create a memory-tuned PySpark SparkSession for 16 GB RAM."""
    configure_windows_spark_env()
    from pyspark.sql import SparkSession

    spark = (
        SparkSession.builder.appName(app_name)
        .master(config.SPARK_MASTER)
        .config("spark.driver.memory", config.SPARK_DRIVER_MEMORY)
        .config("spark.driver.maxResultSize", config.SPARK_DRIVER_MAX_RESULT_SIZE)
        .config("spark.sql.shuffle.partitions", str(config.SPARK_SHUFFLE_PARTITIONS))
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
        .config("spark.sql.parquet.int96RebaseModeInRead", "CORRECTED")
        .config("spark.sql.parquet.datetimeRebaseModeInRead", "CORRECTED")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    return spark


def read_csv_pruned(spark, csv_path: Path, columns: Iterable[str]):
    """Read an IATI CSV in parallel with column pruning."""
    df = (
        spark.read.option("header", "true")
        .option("multiLine", "false")
        .option("quote", '"')
        .option("escape", '"')
        .option("mode", "PERMISSIVE")
        .csv(str(csv_path))
    )
    avail = [c for c in columns if c in df.columns]
    return df.select(*avail)


def write_parquet(df, target_dir: Path, num_partitions: int = 4) -> int:
    """
    Write a Spark DataFrame to partitioned Parquet files via mapInArrow + PyArrow.

    This executes in parallel across Spark partitions without collecting the full
    DataFrame to the driver and avoids Hadoop winutils.exe/NativeIO failures on Windows.
    Returns total rows written.
    """
    import pyarrow as pa
    import pyarrow.parquet as pq
    from pyspark.sql import functions as F
    from pyspark.sql.types import LongType, StructField, StructType

    target_dir = Path(target_dir)
    staging_dir = target_dir.parent / f"._staging_{target_dir.name}_{uuid.uuid4().hex[:8]}"
    staging_dir.mkdir(parents=True, exist_ok=True)
    staging_str = str(staging_dir)

    out_schema = StructType([StructField("rows_written", LongType(), False)])

    def _write_partition(batches):
        writer = None
        part_rows = 0
        out_path = os.path.join(staging_str, f"part-{uuid.uuid4().hex[:12]}.parquet")
        try:
            for batch in batches:
                if batch.num_rows == 0:
                    continue
                if writer is None:
                    writer = pq.ParquetWriter(out_path, batch.schema, compression="snappy")
                writer.write_batch(batch)
                part_rows += batch.num_rows
        finally:
            if writer is not None:
                writer.close()
        yield pa.RecordBatch.from_pydict({"rows_written": [part_rows]})

    try:
        work_df = df.repartition(num_partitions) if num_partitions > 0 else df
        res = work_df.mapInArrow(_write_partition, schema=out_schema).agg(
            F.coalesce(F.sum("rows_written"), F.lit(0)).alias("total")
        ).collect()[0]["total"]
        total_rows = int(res or 0)

        # Handle empty DataFrames cleanly by writing an empty 0-row Parquet with schema
        pq_files = glob.glob(os.path.join(staging_str, "*.parquet"))
        if not pq_files:
            empty_pdf = df.limit(0).toPandas()
            empty_tbl = pa.Table.from_pandas(empty_pdf, preserve_index=False)
            pq.write_table(
                empty_tbl,
                os.path.join(staging_str, "part-00000-empty.parquet"),
                compression="snappy",
            )

        if target_dir.exists():
            shutil.rmtree(target_dir)
        staging_dir.rename(target_dir)
        return total_rows
    except Exception:
        shutil.rmtree(staging_dir, ignore_errors=True)
        raise


def read_parquet(spark, target_dir: Path):
    """
    Read all Parquet part files under target_dir in Spark.

    Passing explicit file paths avoids Hadoop RawLocalFileSystem.listStatus()
    NativeIO$Windows.access0 errors when hadoop.dll is absent on Windows.
    """
    target_dir = Path(target_dir)
    files = sorted(glob.glob(str(target_dir / "*.parquet")))
    if not files:
        raise FileNotFoundError(f"No parquet files found in {target_dir}")
    return spark.read.parquet(*files)
