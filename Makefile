.PHONY: setup test lint scrape upload-s3 snowflake-init snowflake-load dbt-run dbt-test airflow-up dashboard clean

setup:
	python -m pip install -e ".[dev]"

test:
	python -m pytest

lint:
	python -m ruff check src tests airflow/dags dashboard

scrape:
	market-price scrape --sources bapanas,bapanas_producer,pihps,sp2kp --run-date $${RUN_DATE}

upload-s3:
	market-price upload-s3 --run-date $${RUN_DATE}

snowflake-init:
	market-price snowflake-init

snowflake-load:
	market-price snowflake-load --run-date $${RUN_DATE}

dbt-run:
	cd dbt && dbt run

dbt-test:
	cd dbt && dbt test

airflow-up:
	docker compose up airflow-init airflow-webserver airflow-scheduler

dashboard:
	streamlit run dashboard/app.py

clean:
	python -c "import shutil; [shutil.rmtree(p, ignore_errors=True) for p in ['data/raw', 'data/processed', 'dbt/target', '.pytest_cache']]"
