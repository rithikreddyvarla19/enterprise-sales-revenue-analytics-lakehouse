# enterprise-sales-revenue-analytics-lakehouse

Models sales, returns, customers, products, and inventory into auditable revenue marts. The locally tested path covers synthetic source generation and pandas reconciliation; Spark, dbt, and Airflow assets require separate runtime environments.

## Business Problem

Finance, Sales Ops, and Supply Chain all calculate revenue differently:

- Finance nets returns by the return approval date.
- Sales Ops reports gross and net bookings by order date.
- Inventory teams care about sell-through and stockout risk by product, region, and week.
- Customer analytics needs repeat purchase, average order value, and return behavior by segment.

The goal is to land raw CRM/order/returns/inventory extracts, standardize them through a Medallion Architecture, and publish BI-ready marts for Power BI.

## Architecture

See [docs/architecture.md](docs/architecture.md) for the diagram placeholder and implementation notes.

High-level flow:

1. Synthetic source extracts are generated into `sample_data/generated/landing/`.
2. Airflow triggers the daily ingestion DAG.
3. PySpark lands CSV files into an S3-style bronze zone.
4. Silver jobs standardize records, join dimensions, and handle returns.
5. dbt builds star-schema marts and data tests.
6. Power BI connects to the gold layer or cloud warehouse views.

```text
landing csv -> bronze parquet -> silver conformed tables -> dbt marts -> Power BI semantic model
```

## Tools

- AWS S3-style data lake layout: `s3://company-analytics-lake/{bronze,silver,gold}/sales/`
- Azure Data Factory-style ingestion design documented in this repo
- Azure Databricks / PySpark transformations
- dbt for model contracts and BI-facing marts
- Airflow for orchestration
- SQL for schemas, KPI queries, and analyst validation
- Power BI, DAX, Power Query/M documentation
- Great Expectations-style data-quality checks plus pandas-based reconciliation

## Dataset Size

The local generator defaults to roughly:

- 5,000 customers
- 1,000 products
- 25,000 orders
- 60,000 to 90,000 order lines
- 3,000 to 7,000 returns
- weekly inventory snapshots by product and region

The code is written so the same logic can be scaled to millions of records by increasing CLI parameters and running the Spark jobs on Databricks instead of local mode.

## Repository Layout

```text
.
├── dags/                         Airflow DAGs
├── data_quality/                 local validation and reconciliation checks
├── dbt/                          dbt project with staging, intermediate, and mart models
├── docs/                         BI, architecture, and GitHub push documentation
├── sample_data/                  generated data instructions
├── sql/                          schemas and analyst KPI queries
├── src/                          synthetic data and PySpark ETL
└── tests/                        lightweight interview-friendly logic tests
```

## Run Locally

Create an environment:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

Generate sample data:

```bash
python src/generate_synthetic_data.py --customers 5000 --orders 25000 --products 1000
```

Run local quality checks:

```bash
python data_quality/revenue_quality_checks.py
```

Run Spark jobs locally:

```bash
spark-submit src/etl/bronze_ingest.py
spark-submit src/etl/silver_transform.py
spark-submit src/etl/gold_marts.py
```

Run dbt models:

```bash
cd dbt
dbt deps
dbt seed
dbt run
dbt test
```

## KPIs Covered

- Gross sales, net revenue, discounts, COGS, gross margin
- Return rate by product, channel, region, and customer segment
- Customer repeat purchase rate and net revenue per customer
- Inventory sell-through and low-stock exposure
- Regional performance against sales and margin targets
- VLOOKUP-style reconciliation between order lines, returns, and BI totals

## Power BI Notes

- DAX measures are documented in [docs/dax_measures.md](docs/dax_measures.md).
- Power Query/M shaping steps are documented in [docs/power_query_m.md](docs/power_query_m.md).
- Screenshot placeholders live in `docs/architecture.md`.

## Assumptions and Tradeoffs

- Revenue is reported by order date; returns can also be analyzed by approval date.
- Synthetic product costs are stable for simplicity. In a real ERP feed, cost history would be handled with an effective-dated dimension.
- Local Spark jobs write parquet, not Delta, so the project runs without a Databricks cluster. In production I would use Delta Lake tables and optimize high-cardinality joins.
- The generator intentionally creates late returns, missing promo codes, and a few cancelled orders because clean demos hide the problems analysts actually debug.
- Pandas reconciliation loads source extracts in memory and is intended for laptop-sized fixtures. Spark is optional for larger data.
- Local parquet writes are full refreshes and do not provide Delta Lake transactions, schema evolution, or concurrent-write guarantees.
- The repository does not provision Airflow, a Spark cluster, or cloud storage; those paths need integration tests in their deployment environment.
- Revenue must remain positive after approved returns. Missing keys, duplicate order-item identifiers, orphan lines, and over-refunds fail explicitly.

## Debugging Notes

- If Spark complains about Windows paths, run from Git Bash or use absolute paths with forward slashes.
- If dbt profile resolution fails, copy `dbt/profiles.yml.example` into your local dbt profiles directory and update connection details.
- If reconciliation fails by a small amount, check whether cancelled orders were included in the BI extract. This is a common source of month-end variance.

## Resume Bullets

- Built a medallion lakehouse for sales, returns, inventory, and customer analytics using PySpark, dbt, Airflow, and Power BI.
- Designed BI-ready star-schema marts for revenue, profitability, customer behavior, regional performance, and inventory risk.
- Implemented data-quality and reconciliation checks to validate order-line revenue, approved returns, and Power BI KPI totals.

## GitHub Push

Full commands are in [docs/github_push.md](docs/github_push.md). Short version:

```bash
cd enterprise-sales-revenue-analytics-lakehouse
git init -b main
git add .
git commit -m "Initial lakehouse analytics platform"
git remote add origin https://github.com/<your-user>/enterprise-sales-revenue-analytics-lakehouse.git
git push -u origin main
```
