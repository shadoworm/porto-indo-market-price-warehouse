# AGENTS.md

## Communication
- Keep chat casual in Indonesian unless the user asks otherwise.
- When giving options, prefer the 2 best options and recommend one with a practical reason.

## Project Direction
- This repo is a Data Engineering portfolio project for Alan.
- Keep the project focused on end-to-end data engineering: scraping, ingestion, warehouse modeling, orchestration, data quality, and analytics delivery.
- Use Indonesia public market price data as the business context.
- Do not add marketplace scraping unless compliance and anti-bot risks are reviewed first.

## Stack
- Python for scraping, ingestion, and warehouse loading.
- AWS S3 for raw/bronze landing.
- Snowflake for the cloud warehouse.
- dbt for transformations, tests, and documentation.
- Airflow with Docker Compose for orchestration.
- Streamlit for BI-style demo.

## Commands
- Install dependencies: `make setup`
- Run tests: `make test`
- Scrape public sources: `make scrape`
- Upload raw files to S3: `make upload-s3`
- Initialize Snowflake: `make snowflake-init`
- Load Snowflake raw table: `make snowflake-load`
- Run dbt: `.\scripts\dbt.ps1 run`
- Test dbt: `.\scripts\dbt.ps1 test`
- Start dashboard: `make dashboard`
