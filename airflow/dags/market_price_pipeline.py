from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


PROJECT_DIR = "/opt/airflow/project"


default_args = {
    "owner": "alan",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


with DAG(
    dag_id="market_price_warehouse_daily",
    description="Scrape Indonesia market prices and publish Snowflake marts.",
    default_args=default_args,
    start_date=datetime(2026, 7, 7),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    tags=["portfolio", "market-price", "snowflake"],
) as dag:
    scrape = BashOperator(
        task_id="scrape_public_market_prices",
        bash_command=(
            f"cd {PROJECT_DIR} && "
            "market-price scrape --sources bapanas,bapanas_producer,pihps,sp2kp --run-date {{ ds }}"
        ),
    )

    upload_s3 = BashOperator(
        task_id="upload_raw_files_to_s3",
        bash_command=f"cd {PROJECT_DIR} && market-price upload-s3 --run-date {{ ds }}",
    )

    snowflake_init = BashOperator(
        task_id="init_snowflake_objects",
        bash_command=f"cd {PROJECT_DIR} && market-price snowflake-init",
    )

    snowflake_load = BashOperator(
        task_id="load_raw_prices_to_snowflake",
        bash_command=f"cd {PROJECT_DIR} && market-price snowflake-load --run-date {{ ds }}",
    )

    dbt_run = BashOperator(
        task_id="build_dbt_models",
        bash_command=(
            f"cd {PROJECT_DIR}/dbt && "
            "dbt run --profiles-dir ."
        ),
    )

    dbt_test = BashOperator(
        task_id="test_dbt_models",
        bash_command=(
            f"cd {PROJECT_DIR}/dbt && "
            "dbt test --profiles-dir ."
        ),
    )

    scrape >> upload_s3 >> snowflake_init >> snowflake_load >> dbt_run >> dbt_test
