# Architecture

Diagram placeholder for README screenshots:

```mermaid
flowchart LR
    A["Synthetic CRM/ERP extracts"] --> B["Landing zone: sample_data/generated/landing"]
    B --> C["Bronze: raw parquet"]
    C --> D["Silver: conformed sales line, customer, product, inventory"]
    D --> E["dbt intermediate models"]
    E --> F["Gold marts: fact and dimension tables"]
    F --> G["Power BI semantic model"]
    H["Airflow"] --> B
    H --> C
    H --> D
    H --> E
    I["Data quality checks"] --> D
    I --> F
```

## Azure Data Factory-Style Ingestion Design

- Pipeline: `pl_sales_daily_extract_to_lake`
- Trigger: daily at 04:00 local business timezone
- Activities:
  - Get metadata for source files
  - Copy data to landing path partitioned by `load_date`
  - Validate row count against source manifest
  - Start Databricks notebook/job for bronze ingestion
  - Write audit row with file names, row counts, and status

## Medallion Zones

- Bronze keeps source columns and audit metadata.
- Silver enforces types, removes cancelled-order revenue, joins approved returns, and standardizes dates.
- Gold publishes facts and dimensions with business names that match Power BI.

## Operational Notes

- Late-arriving returns are expected. The dbt models should be incremental on both order date and return approval date in a real deployment.
- The local version writes parquet because it is easy to run. Production should use Delta tables with `OPTIMIZE` and Z-ordering on `order_date`, `customer_id`, and `product_id`.
- Screenshot placeholder: add dashboard screenshots under `docs/screenshots/` after building the Power BI report.
