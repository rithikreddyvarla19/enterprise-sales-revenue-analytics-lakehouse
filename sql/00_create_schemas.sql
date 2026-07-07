-- Databricks/Spark SQL style schemas. In production these would be Unity Catalog catalogs.
CREATE SCHEMA IF NOT EXISTS bronze_sales;
CREATE SCHEMA IF NOT EXISTS silver_sales;
CREATE SCHEMA IF NOT EXISTS gold_sales;

CREATE TABLE IF NOT EXISTS gold_sales.dim_customer (
    customer_id STRING,
    customer_name STRING,
    segment STRING,
    home_region STRING,
    signup_date DATE,
    is_loyalty_member BOOLEAN,
    account_status STRING
);

CREATE TABLE IF NOT EXISTS gold_sales.dim_product (
    product_id STRING,
    sku STRING,
    category STRING,
    subcategory STRING,
    unit_cost DOUBLE,
    list_price DOUBLE,
    launch_date DATE,
    is_active BOOLEAN
);

CREATE TABLE IF NOT EXISTS gold_sales.fct_sales_daily (
    order_date DATE,
    region STRING,
    channel STRING,
    category STRING,
    segment STRING,
    units_sold BIGINT,
    gross_sales DOUBLE,
    net_sales DOUBLE,
    refund_amount DOUBLE,
    net_revenue DOUBLE,
    cogs DOUBLE,
    gross_margin DOUBLE,
    orders BIGINT,
    customers BIGINT,
    gross_margin_pct DOUBLE
);
