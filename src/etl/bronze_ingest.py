from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp, input_file_name, lit


PROJECT_ROOT = Path(__file__).resolve().parents[2]
LANDING_DIR = PROJECT_ROOT / "sample_data" / "generated" / "landing"
BRONZE_DIR = PROJECT_ROOT / "lake" / "bronze" / "sales"

TABLES = [
    "customers",
    "products",
    "sales_orders",
    "sales_order_items",
    "returns",
    "inventory_snapshots",
]


def main() -> None:
    spark = (
        SparkSession.builder.appName("enterprise-sales-bronze-ingest")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )

    for table in TABLES:
        source_path = str(LANDING_DIR / f"{table}.csv")
        target_path = str(BRONZE_DIR / table)
        df = (
            spark.read.option("header", True)
            .option("inferSchema", True)
            .csv(source_path)
            .withColumn("_ingested_at_utc", current_timestamp())
            .withColumn("_source_file", input_file_name())
            .withColumn("_source_system", lit("synthetic_sales_extract"))
        )
        df.write.mode("overwrite").parquet(target_path)
        print(f"bronze wrote {table}: {df.count():,} rows")

    spark.stop()


if __name__ == "__main__":
    main()
