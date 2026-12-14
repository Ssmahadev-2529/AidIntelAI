"""End-to-end PySpark orchestrator for BDA-495 Phases 4 through 8."""

import time

from src.budget_analysis import run_budget_analysis
from src.data_cleaning import run_cleaning_pipeline
from src.data_integration import run_integration_pipeline
from src.data_validation import run_financial_validation
from src.development_need_analysis import run_development_need_pipeline
from src.geospatial_subnational import run_geospatial_subnational_pipeline
from src.medallion_network_analysis import run_medallion_and_network_pipeline
from src.root_cause_analysis import run_root_cause_analysis
from src.spark_performance_lab import run_spark_performance_lab
from src.spark_session import create_spark_session, get_logger
from src.transaction_analysis import run_transaction_and_utilization_analysis

logger = get_logger("main")


def main() -> None:
    t0 = time.time()
    logger.info("=== BDA-495 Pipeline Started ===")
    spark = create_spark_session("BDA495-FullPipeline")
    try:
        run_financial_validation(spark)
        run_cleaning_pipeline(spark)
        recon = run_integration_pipeline(spark)
        if not recon.get("reconciliation_passed"):
            raise RuntimeError("Phase 6 source reconciliation failed!")
        run_budget_analysis(spark)
        run_transaction_and_utilization_analysis(spark)
        run_root_cause_analysis(spark)
        run_development_need_pipeline(spark)
        run_geospatial_subnational_pipeline(spark)
        run_spark_performance_lab(spark)
        run_medallion_and_network_pipeline(spark)
        logger.info("=== BDA-495 Pipeline Completed in %.2fs ===", time.time() - t0)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
