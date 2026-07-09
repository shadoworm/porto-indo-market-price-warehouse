# PRD: Indonesia Market Price Warehouse

## 1. Product Summary

Build an end-to-end Data Engineering portfolio project that turns public Indonesian market price data into an analytics-ready warehouse and BI demo.

The project should show Alan can design pipelines, model warehouse tables, apply data quality checks, orchestrate workflows, and communicate useful data products to analysts or business users.

Deadline for v1: Sunday, July 12, 2026.

## 2. Goals

- Collect public commodity price data from Indonesian market price sources.
- Store raw responses and scrape audit metadata for traceability.
- Land raw files in AWS S3.
- Load normalized price observations into Snowflake.
- Build dbt staging and marts using dimensional modeling.
- Validate quality with dbt tests and audit tables.
- Orchestrate the pipeline with Airflow.
- Present insights in a Streamlit dashboard.

## 3. Non-Goals

- Do not scrape Tokopedia, Shopee, TikTok Shop, or other marketplace listing pages in v1.
- Do not bypass captcha, login walls, request signatures, device fingerprints, or anti-bot controls.
- Do not build a production-grade infrastructure module in v1.
- Do not handle personally identifiable data.

## 4. Users

- Recruiters and hiring managers evaluating Data Engineer capability.
- Analysts who need clean commodity price marts.
- Business stakeholders who want price movement, consumer-vs-producer markup, and volatility monitoring.

## 5. Success Criteria

- A reviewer can run the public-source pipeline locally.
- The project can run against AWS S3 and Snowflake after `.env` is configured.
- Raw data, audit logs, staging models, marts, tests, Airflow DAG, and dashboard are all present.
- dbt marts include daily price facts and source, commodity, region, and date dimensions.
- Dashboard shows price trends, consumer-vs-producer markup, volatile commodities, freshness, and quality status.
- README explains setup, architecture, cost guardrails, and portfolio relevance.

## 6. Data Sources

Primary sources:

- PIHPS Bank Indonesia: public national food price page.
- Open Data Badan Pangan Nasional: official public food data portal.
- SP2KP Kemendag: public price monitoring portal.

The scraper layer must keep source adapters independent so new sources can be added without changing the warehouse contract.

## 7. Functional Requirements

- Scrape public pages with a custom user agent and rate limit.
- Save raw response text by source and run date.
- Save scrape audit rows with status code, content type, fetched timestamp, record count, and error message.
- Normalize observations to this contract:
- `source`
  - `observed_date`
  - `region_name`
  - `market_name`
  - `commodity_name`
  - `unit`
  - `price_idr`
- Upload raw/audit files to S3 partitioned by run date.
- Initialize Snowflake database, schemas, warehouse, and raw table.
- Load normalized observations to `RAW.MARKET_PRICES`.
- Build dbt staging and marts.
- Run dbt tests and freshness checks.
- Serve Streamlit dashboard from latest local processed CSV or Snowflake marts.

## 8. Data Model

Warehouse layers:

- `RAW.MARKET_PRICES`: append-only normalized observations loaded from Python.
- `STAGING.STG_MARKET_PRICES`: cleaned names, positive prices, stable observation IDs.
- `MARTS.FACT_DAILY_PRICES`: one row per source, date, region, market, commodity.
- `MARTS.DIM_COMMODITY`: commodity and unit.
- `MARTS.DIM_REGION`: region and market.
- `MARTS.DIM_SOURCE`: public source metadata.
- `MARTS.DIM_DATE`: date attributes.
- `AUDIT.DATA_QUALITY_SUMMARY`: row count, freshness window, source count, invalid price count.

## 9. Data Quality Requirements

- Observation ID must be unique and not null.
- Source must be one of `bapanas_national`, `bapanas_producer_national`, `pihps`, or `sp2kp` in v1.
- Date, commodity, and price must be not null.
- Price must be positive and below `1,000,000` IDR for v1 commodity monitoring.
- Source freshness warns after 2 days and errors after 7 days.
- Failed scrapes must be captured in audit logs instead of silently ignored.

## 10. Tech Stack

- Python 3.11
- requests, BeautifulSoup, pandas
- AWS S3 through boto3
- Snowflake connector and dbt Snowflake
- dbt Core
- Airflow 2.10 with Docker Compose
- Streamlit and Plotly
- pytest and ruff

## 11. Cost and Safety Guardrails

- Use Snowflake trial credits.
- Use `X-SMALL` warehouse with `AUTO_SUSPEND = 60`.
- Store small raw files only during development.
- Add S3 lifecycle cleanup for raw development objects.
- Never commit secrets.
- Keep `.env.example` as the only committed credential template.

## 12. Delivery Plan

- Day 1: repo scaffold, PRD, README, local public-source pipeline.
- Day 2: public scraper adapters including Bapanas historical publication, normalization, audit files, tests.
- Day 3: S3 upload and Snowflake raw loading.
- Day 4: dbt staging, marts, tests, and docs.
- Day 5: Airflow DAG, Streamlit dashboard, website portfolio case study update.

## 13. Acceptance Tests

- `make test` passes locally.
- `market-price scrape --sources bapanas,bapanas_producer,pihps,sp2kp --run-date 2026-07-07` writes processed CSV and audit JSONL.
- `market-price upload-s3 --run-date 2026-07-07` uploads raw files after AWS env is configured.
- `market-price snowflake-init` creates warehouse, database, schemas, and raw table.
- `market-price snowflake-load --run-date 2026-07-07` appends rows to Snowflake raw table.
- `dbt run --profiles-dir dbt` and `dbt test --profiles-dir dbt` pass after Snowflake is configured.
- `streamlit run dashboard/app.py` opens a working BI demo.
