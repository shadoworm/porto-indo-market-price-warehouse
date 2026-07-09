# Indonesia Market Price Warehouse

End-to-end Data Engineering portfolio project for public Indonesian market price intelligence.

The pipeline collects public consumer and producer market price data, stores raw responses for audit, lands files in AWS S3, loads normalized observations into Snowflake, transforms them into analytics marts with dbt, orchestrates the flow with Airflow, and serves a Streamlit BI demo.

## Why This Project

This project is designed to match practical Data Engineer requirements:

- Python and SQL for ingestion, transformation, and analytics.
- ETL/ELT workflow from raw public data to modeled warehouse marts.
- AWS S3 and Snowflake as real cloud components.
- Dimensional modeling through fact and dimension tables.
- Data quality checks, freshness monitoring, and audit logs.
- Airflow and Docker for orchestration and repeatability.
- Streamlit dashboard for trend, consumer-vs-producer markup, volatility, and quality status.

## Architecture

```mermaid
flowchart LR
  A[Public price sources] --> B[Python scrapers]
  B --> C[Local raw audit files]
  C --> D[AWS S3 raw landing]
  B --> E[Normalized CSV]
  E --> F[Snowflake RAW]
  F --> G[dbt STAGING]
  G --> H[dbt MARTS]
  H --> I[Streamlit dashboard]
  J[Airflow DAG] --> B
  J --> D
  J --> F
  J --> G
  J --> H
```

## Data Sources

Primary public sources:

- PIHPS Bank Indonesia: `https://www.bi.go.id/hargapangan`
- Open Data Badan Pangan Nasional: `https://data.badanpangan.go.id/`
- SP2KP Kemendag: `https://sp2kp.kemendag.go.id/`

The current implementation includes:

- `bapanas`: national monthly consumer price publication scraper with historical rows.
- `bapanas_producer`: national monthly producer price publication scraper with historical rows.
- `pihps`: public page fetcher and visible-price parser.
- `sp2kp`: public page fetcher and visible-price parser.

Scraping rules:

- No login-only data.
- No captcha bypass.
- No anti-bot circumvention.
- Rate-limited requests.
- Raw response and scrape status are stored for audit.

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
make setup
copy .env.example .env
make test
make scrape
make dashboard
```

On macOS/Linux, use `source .venv/bin/activate` instead of the Windows activate command.

## Cloud Setup

Full setup guide: [`docs/CLOUD_SETUP.md`](docs/CLOUD_SETUP.md).

### Snowflake

Use a trial account and keep cost low:

- Warehouse: `X-SMALL`
- Auto-suspend: `60 seconds`
- Auto-resume: enabled
- Avoid disabling auto-suspend

Initialize objects:

```bash
make snowflake-init
```

Load processed observations:

```bash
make snowflake-load
```

### AWS S3

Create one bucket for raw landing and set:

```text
S3_BUCKET=your-market-price-raw-bucket
S3_RAW_PREFIX=raw/market_prices
AWS_REGION=ap-southeast-1
```

Upload raw/audit files:

```bash
make upload-s3
```

Recommended guardrail: add a lifecycle rule to expire `raw/market_prices/*` after 30 days during portfolio development.

## dbt

Run transformations:

```bash
.\scripts\dbt.ps1 run
.\scripts\dbt.ps1 test
.\scripts\dbt.ps1 source-freshness
```

Warehouse layers:

- `RAW.MARKET_PRICES`: loaded normalized observations.
- `STAGING.STG_MARKET_PRICES`: cleaned records with stable observation IDs.
- `MARTS.FACT_DAILY_PRICES`: daily price fact table.
- `MARTS.DIM_COMMODITY`, `DIM_REGION`, `DIM_SOURCE`, `DIM_DATE`: analytics dimensions.
- `AUDIT.DATA_QUALITY_SUMMARY`: quality and freshness summary.

## Airflow

```bash
docker compose up airflow-init airflow-webserver airflow-scheduler
```

Open Airflow at `http://localhost:8080` with:

- Username: `admin`
- Password: `admin`

DAG: `market_price_warehouse_daily`

## Dashboard

Deployment guide: [`docs/STREAMLIT_DEPLOY.md`](docs/STREAMLIT_DEPLOY.md).

Run with latest local processed data:

```bash
STREAMLIT_SOURCE=local streamlit run dashboard/app.py
```

Run with Snowflake marts:

```bash
STREAMLIT_SOURCE=snowflake streamlit run dashboard/app.py
```

## Portfolio Case Study Summary

Run evidence: [`docs/RUN_EVIDENCE.md`](docs/RUN_EVIDENCE.md).

Dashboard screenshot: [`docs/dashboard-snowflake.png`](docs/dashboard-snowflake.png).

Title: Indonesia Market Price Data Warehouse

Problem: Public price signals are spread across sources and hard to compare consistently by commodity, price layer, and date.

Solution: Build a governed ELT pipeline that captures raw public data, normalizes observations, publishes Snowflake marts, validates quality, and exposes consumer-vs-producer price movement through a Streamlit dashboard.

Outputs:

- S3 raw landing structure with audit files.
- Snowflake fact and dimension marts.
- dbt tests and freshness checks.
- Airflow DAG for daily orchestration.
- Streamlit dashboard for trend, consumer-vs-producer markup, volatility, and quality status.

## Recommended Learning Flow

Run the pipeline yourself in stages:

```bash
market-price scrape --sources bapanas --run-date 2026-07-07
market-price scrape --sources bapanas,bapanas_producer,pihps,sp2kp --run-date 2026-07-07
```

Use `bapanas` first because it produces enough historical rows to analyze trends. Then run all public sources to add producer-side price history and capture raw/audit evidence from PIHPS and SP2KP too.
