from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import coalesce, col, lit, to_date, when
from pyspark.sql.functions import round as spark_round

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BRONZE_DIR = PROJECT_ROOT / "lake" / "bronze" / "sales"
SILVER_DIR = PROJECT_ROOT / "lake" / "silver" / "sales"


def main() -> None:
    spark = (
        SparkSession.builder.appName("enterprise-sales-silver-transform")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )

    orders = spark.read.parquet(str(BRONZE_DIR / "sales_orders")).withColumn(
        "order_date", to_date("order_date")
    )
    items = spark.read.parquet(str(BRONZE_DIR / "sales_order_items"))
    customers = spark.read.parquet(str(BRONZE_DIR / "customers")).withColumn(
        "signup_date", to_date("signup_date")
    )
    products = spark.read.parquet(str(BRONZE_DIR / "products")).withColumn(
        "launch_date", to_date("launch_date")
    )
    returns = spark.read.parquet(str(BRONZE_DIR / "returns")).withColumn(
        "return_date", to_date("return_date")
    )
    inventory = spark.read.parquet(str(BRONZE_DIR / "inventory_snapshots")).withColumn(
        "snapshot_date", to_date("snapshot_date")
    )

    approved_returns = (
        returns.where(col("approval_status") == "Approved")
        .groupBy("order_item_id")
        .sum("refund_amount", "return_quantity")
    )
    approved_returns = approved_returns.withColumnRenamed(
        "sum(refund_amount)", "approved_refund_amount"
    ).withColumnRenamed("sum(return_quantity)", "returned_quantity")

    sales_line = (
        items.join(orders, "order_id", "left")
        .join(
            customers.select("customer_id", "segment", "home_region", "is_loyalty_member"),
            "customer_id",
            "left",
        )
        .join(products.select("product_id", "category", "subcategory", "sku"), "product_id", "left")
        .join(approved_returns, "order_item_id", "left")
        .withColumn("approved_refund_amount", coalesce(col("approved_refund_amount"), lit(0.0)))
        .withColumn("returned_quantity", coalesce(col("returned_quantity"), lit(0)))
        .withColumn(
            "net_revenue_after_returns",
            spark_round(col("net_sales") - col("approved_refund_amount"), 2),
        )
        .withColumn(
            "gross_margin_after_returns",
            spark_round(col("net_revenue_after_returns") - col("cogs"), 2),
        )
        .withColumn("is_returned", col("returned_quantity") > 0)
        .withColumn("is_completed_order", col("order_status") == "Completed")
    )

    product_inventory = inventory.withColumn(
        "available_qty",
        when(col("on_hand_qty") - col("reserved_qty") < 0, 0).otherwise(
            col("on_hand_qty") - col("reserved_qty")
        ),
    ).withColumn("is_below_reorder_point", col("available_qty") < col("reorder_point"))

    sales_line.write.mode("overwrite").partitionBy("region").parquet(str(SILVER_DIR / "sales_line"))
    customers.write.mode("overwrite").parquet(str(SILVER_DIR / "customers"))
    products.write.mode("overwrite").parquet(str(SILVER_DIR / "products"))
    product_inventory.write.mode("overwrite").partitionBy("region").parquet(
        str(SILVER_DIR / "inventory_snapshot")
    )

    print("silver transform completed")
    spark.stop()


if __name__ == "__main__":
    main()
