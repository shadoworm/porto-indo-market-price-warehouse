# Run Evidence

Evidence captured from the real AWS S3 and Snowflake run on 2026-07-09.

## Pipeline Run

- Run date loaded: `2026-07-07`
- Sources requested: `bapanas`, `bapanas_producer`, `pihps`, `sp2kp`
- Normalized rows loaded to Snowflake raw: `2,233`
- Analytics fact rows built by dbt: `2,233`
- Commodity dimension rows: `42`
- Date dimension rows: `85`
- Source dimension rows: `2`
- Observed date range: `2019-01-01` to `2026-01-01`
- Invalid price count: `0`

## AWS S3 Raw Landing

Bucket:

```text
s3://alan-market-price-raw-743107202800-20260709
```

Uploaded raw and audit objects:

```text
raw/market_prices/source=audit/run_date=2026-07-07/scrape_audit.jsonl
raw/market_prices/source=bapanas_national/run_date=2026-07-07/raw_response.txt
raw/market_prices/source=bapanas_producer_national/run_date=2026-07-07/raw_response.txt
raw/market_prices/source=pihps/run_date=2026-07-07/raw_response.txt
raw/market_prices/source=sp2kp/run_date=2026-07-07/raw_response.txt
```

S3 guardrails:

- Public access blocked.
- Raw development files expire after 30 days via lifecycle rule.
- Raw objects are partitioned by source and run date.

## Snowflake Warehouse

Database:

```text
INDO_MARKET_PRICE
```

Published layers:

- `RAW.MARKET_PRICES`
- `STAGING.STG_MARKET_PRICES`
- `MARTS.FACT_DAILY_PRICES`
- `MARTS.DIM_SOURCE`
- `MARTS.DIM_COMMODITY`
- `MARTS.DIM_REGION`
- `MARTS.DIM_DATE`
- `AUDIT.DATA_QUALITY_SUMMARY`
- `AUDIT.PRICE_SANITY`

Source dimension:

| Source Label | Layer |
|---|---|
| Badan Pangan Nasional | Consumer |
| Badan Pangan Nasional - Produsen | Producer |

## dbt Verification

Commands:

```powershell
.\scripts\dbt.ps1 run
.\scripts\dbt.ps1 test
.\scripts\dbt.ps1 source-freshness
```

Results:

- `dbt run`: `8` models completed successfully.
- `dbt test`: `14` tests passed, `0` warnings, `0` errors.
- `dbt source freshness`: `PASS` for `raw.market_prices`.

Test coverage includes:

- Accepted source values.
- Not-null checks for source, date, commodity, price, and observation IDs.
- Unique checks for observation IDs.
- Relationship checks from fact table to dimensions.
- Price sanity check for unrealistic values.

## Dashboard Evidence

Screenshot:

![Snowflake dashboard](dashboard-snowflake.png)

Dashboard modes:

- Local processed CSV: `STREAMLIT_SOURCE=local`
- Snowflake marts: `STREAMLIT_SOURCE=snowflake`

Snowflake dashboard URL during local run:

```text
http://localhost:8502
```

Dashboard views:

- Monthly price trend by commodity group.
- Consumer vs producer markup.
- Most volatile observations.
- Data quality status.
