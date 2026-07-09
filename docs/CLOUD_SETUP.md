# Cloud Setup: AWS S3 + Snowflake

This guide connects the local scraper output to real AWS S3 and Snowflake.

## 1. Prepare Local Data

Run the scraper first:

```powershell
cd D:\Project\porto-indo-market-price-warehouse
.\.venv\Scripts\activate
market-price scrape --sources bapanas,bapanas_producer,pihps,sp2kp --run-date 2026-07-09
```

Expected local output:

```text
data/processed/run_date=2026-07-09/market_prices.csv
data/raw/audit/run_date=2026-07-09/scrape_audit.jsonl
```

## 2. Fill `.env`

Copy `.env.example` to `.env` if needed, then fill these values:

```text
AWS_PROFILE=default
AWS_REGION=ap-southeast-1
S3_BUCKET=<your-unique-bucket-name>
S3_RAW_PREFIX=raw/market_prices

SNOWFLAKE_ACCOUNT=<account_identifier>
SNOWFLAKE_USER=<username>
SNOWFLAKE_PASSWORD=<password>
SNOWFLAKE_ROLE=SYSADMIN
SNOWFLAKE_WAREHOUSE=WH_XS_MARKET_PRICE
SNOWFLAKE_DATABASE=INDO_MARKET_PRICE
SNOWFLAKE_SCHEMA=RAW
```

Check required values without printing secrets:

```powershell
market-price check-env
```

## 3. AWS S3

Create a bucket in `ap-southeast-1` or your chosen region. Recommended naming pattern:

```text
alan-market-price-raw-<short-random-suffix>
```

Configure AWS credentials locally using AWS CLI or an existing named profile:

```powershell
aws configure --profile default
aws sts get-caller-identity --profile default
```

Upload raw scrape artifacts:

```powershell
market-price upload-s3 --run-date 2026-07-09
```

Expected S3 layout:

```text
s3://<bucket>/raw/market_prices/source=bapanas_national/run_date=2026-07-09/raw_response.txt
s3://<bucket>/raw/market_prices/source=bapanas_producer_national/run_date=2026-07-09/raw_response.txt
s3://<bucket>/raw/market_prices/source=audit/run_date=2026-07-09/scrape_audit.jsonl
```

Cost guardrail: add an S3 lifecycle rule to expire `raw/market_prices/*` after 30 days while developing.

## 4. Snowflake

Use an `X-SMALL` warehouse and keep auto-suspend enabled.

Initialize Snowflake objects:

```powershell
market-price snowflake-init
```

Load normalized observations:

```powershell
market-price snowflake-load --run-date 2026-07-09
```

Run dbt:

```powershell
.\scripts\dbt.ps1 run
.\scripts\dbt.ps1 test
.\scripts\dbt.ps1 source-freshness
```

## 5. Dashboard From Snowflake

After dbt succeeds:

```powershell
$env:STREAMLIT_SOURCE='snowflake'
streamlit run dashboard/app.py
```

Use local mode if you only want to review the processed CSV:

```powershell
$env:STREAMLIT_SOURCE='local'
streamlit run dashboard/app.py
```

## Troubleshooting

- If `snowflake-init` fails on role permission, use a role that can create warehouse, database, and schema.
- If `upload-s3` fails with `NoCredentialsError`, run `aws configure --profile default` or update `AWS_PROFILE`.
- If `snowflake-load` inserts zero rows, rerun the scraper for the same `--run-date` and confirm the processed CSV exists.
- If dbt cannot find credentials, run dbt from the `dbt` folder with `--profiles-dir .`.
