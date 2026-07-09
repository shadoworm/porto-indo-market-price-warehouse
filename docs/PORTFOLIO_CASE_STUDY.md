# Portfolio Case Study: Indonesia Market Price Data Warehouse

## Headline

Public Indonesian market prices into governed Snowflake marts and a BI-ready dashboard.

## Context

Commodity price information is useful for monitoring regional cost movement, but public signals often live across separate pages and formats. This project builds a reliable analytics layer from those public sources.

## What I Built

- Python scraper layer with rate limits and raw response audit.
- Bapanas public historical monthly consumer and producer price scrapers for a larger analysis-ready dataset.
- AWS S3 raw landing pattern for traceability.
- Snowflake raw table for normalized price observations.
- dbt staging and marts using fact and dimension modeling.
- dbt tests for uniqueness, relationships, freshness, and price sanity.
- Airflow DAG for daily orchestration.
- Streamlit dashboard for trend, consumer-vs-producer markup, volatility, and quality status.

## Data Engineering Signals

- Python and SQL proficiency.
- ETL/ELT design from raw data to analytics marts.
- Cloud warehouse modeling with Snowflake.
- Data quality and governance through audit logs and tests.
- Orchestration and containerization with Airflow and Docker.
- Analyst-friendly output through a dashboard.

## Suggested Website Entry

Problem: Commodity price signals are spread across public sources and hard to compare consistently by date, region, market, and commodity.

Solution: Build an end-to-end ELT workflow that scrapes public price pages, stores raw audit files in S3, loads Snowflake raw tables, models dimensional marts with dbt, and exposes trends through Streamlit.

Outputs:

- Snowflake daily price fact and dimensions.
- dbt quality and freshness checks.
- Airflow DAG.
- Streamlit monitoring dashboard.
