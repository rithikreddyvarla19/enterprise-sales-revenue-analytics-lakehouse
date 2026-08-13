from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    countDistinct,
    date_trunc,
)
from pyspark.sql.functions import (
    round as spark_round,
)
from pyspark.sql.functions import (
    sum as spark_sum,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SILVER_DIR = PROJECT_ROOT / "lake" / "silver" / "sales"
GOLD_DIR = PROJECT_ROOT / "lake" / "gold" / "sales"


def main() -> None:
    spark = SparkSession.builder.appName("enterprise-sales-gold-marts").getOrCreate()
    sales_line = spark.read.parquet(str(SILVER_DIR / "sales_line")).where(col("is_completed_order"))
    customers = spark.read.parquet(str(SILVER_DIR / "customers"))
    products = spark.read.parquet(str(SILVER_DIR / "products"))
    inventory = spark.read.parquet(str(SILVER_DIR / "inventory_snapshot"))

    fct_sales_daily = (
        sales_line.groupBy("order_date", "region", "channel", "category", "segment")
        .agg(
            spark_sum("quantity").alias("units_sold"),
            spark_sum("gross_sales").alias("gross_sales"),
            spark_sum("net_sales").alias("net_sales"),
            spark_sum("approved_refund_amount").alias("refund_amount"),
            spark_sum("net_revenue_after_returns").alias("net_revenue"),
            spark_sum("cogs").alias("cogs"),
            spark_sum("gross_margin_after_returns").alias("gross_margin"),
            countDistinct("order_id").alias("orders"),
            countDistinct("customer_id").alias("customers"),
        )
        .withColumn("gross_margin_pct", spark_round(col("gross_margin") / col("net_revenue"), 4))
    )

    customer_month = (
        sales_line.withColumn("order_month", date_trunc("month", col("order_date")))
        .groupBy("customer_id", "order_month")
        .agg(
            countDistinct("order_id").alias("orders"),
            spark_sum("net_revenue_after_returns").alias("net_revenue"),
            spark_sum("approved_refund_amount").alias("refund_amount"),
        )
    )

    inventory_weekly = inventory.groupBy("snapshot_date", "region").agg(
        spark_sum("available_qty").alias("available_qty"),
        spark_sum("reorder_point").alias("reorder_point_qty"),
        spark_sum(col("is_below_reorder_point").cast("int")).alias(
            "sku_region_below_reorder_point"
        ),
    )

    fct_sales_daily.write.mode("overwrite").parquet(str(GOLD_DIR / "fct_sales_daily"))
    customer_month.write.mode("overwrite").parquet(str(GOLD_DIR / "fct_customer_month"))
    inventory_weekly.write.mode("overwrite").parquet(str(GOLD_DIR / "fct_inventory_weekly"))
    customers.write.mode("overwrite").parquet(str(GOLD_DIR / "dim_customer"))
    products.write.mode("overwrite").parquet(str(GOLD_DIR / "dim_product"))

    print("gold marts completed")
    spark.stop()


if __name__ == "__main__":
    main()
