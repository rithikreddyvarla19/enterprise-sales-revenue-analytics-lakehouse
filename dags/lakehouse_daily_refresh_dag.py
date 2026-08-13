from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_ROOT = Path(__file__).resolve().parents[1]

default_args = {
    "owner": "analytics-engineering",
    "retries": 1,
    "retry_delay": timedelta(minutes=10),
}


with DAG(
    dag_id="enterprise_sales_lakehouse_daily_refresh",
    default_args=default_args,
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule="0 5 * * *",
    catchup=False,
    tags=["sales", "lakehouse", "powerbi"],
) as dag:
    generate_sample_extracts = BashOperator(
        task_id="generate_sample_extracts",
        bash_command=f"cd {PROJECT_ROOT} && python src/generate_synthetic_data.py --customers 5000 --orders 25000 --products 1000",
    )

    bronze_ingest = BashOperator(
        task_id="bronze_ingest",
        bash_command=f"cd {PROJECT_ROOT} && spark-submit src/etl/bronze_ingest.py",
    )

    silver_transform = BashOperator(
        task_id="silver_transform",
        bash_command=f"cd {PROJECT_ROOT} && spark-submit src/etl/silver_transform.py",
    )

    gold_marts = BashOperator(
        task_id="gold_marts",
        bash_command=f"cd {PROJECT_ROOT} && spark-submit src/etl/gold_marts.py",
    )

    data_quality = BashOperator(
        task_id="data_quality_reconciliation",
        bash_command=f"cd {PROJECT_ROOT} && python data_quality/revenue_quality_checks.py",
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"cd {PROJECT_ROOT / 'dbt'} && dbt build",
    )

    (
        generate_sample_extracts
        >> bronze_ingest
        >> silver_transform
        >> gold_marts
        >> data_quality
        >> dbt_build
    )
