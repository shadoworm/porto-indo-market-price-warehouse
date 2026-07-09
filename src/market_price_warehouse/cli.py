from __future__ import annotations

import argparse
import time
from datetime import date

from market_price_warehouse.config import get_config
from market_price_warehouse.ingestion.local_files import read_processed_prices, write_scrape_results
from market_price_warehouse.ingestion.s3 import upload_directory_to_s3
from market_price_warehouse.scrapers import (
    BapanasNationalScraper,
    BapanasProducerNationalScraper,
    PIHPSScraper,
    SP2KPScraper,
)


def parse_run_date(value: str | None) -> date:
    if not value:
        return date.today()
    return date.fromisoformat(value)


def build_scrapers(source_names: list[str]):
    config = get_config()
    available = {
        "bapanas": BapanasNationalScraper(user_agent=config.scrape_user_agent),
        "bapanas_producer": BapanasProducerNationalScraper(user_agent=config.scrape_user_agent),
        "pihps": PIHPSScraper(user_agent=config.scrape_user_agent),
        "sp2kp": SP2KPScraper(user_agent=config.scrape_user_agent),
    }
    return [available[name] for name in source_names if name in available]


def scrape_command(args: argparse.Namespace) -> None:
    config = get_config()
    run_date = parse_run_date(args.run_date)
    sources = [source.strip() for source in args.sources.split(",") if source.strip()]
    scrapers = build_scrapers(sources)

    results = []
    for index, scraper in enumerate(scrapers):
        if index > 0:
            time.sleep(config.scrape_rate_limit_seconds)
        results.append(scraper.fetch(run_date))

    prices_file, audit_file = write_scrape_results(
        raw_dir=config.local_raw_dir,
        processed_dir=config.local_processed_dir,
        run_date=run_date,
        results=results,
    )
    total_records = sum(len(result.records) for result in results)
    print(f"Wrote {total_records} normalized records to {prices_file}")
    print(f"Wrote scrape audit to {audit_file}")


def upload_s3_command(args: argparse.Namespace) -> None:
    config = get_config()
    run_date = parse_run_date(args.run_date)
    keys = upload_directory_to_s3(
        local_dir=config.local_raw_dir,
        bucket=config.s3_bucket,
        prefix=config.s3_raw_prefix,
        run_date=run_date,
        aws_profile=config.aws_profile,
        aws_region=config.aws_region,
    )
    print(f"Uploaded {len(keys)} files to s3://{config.s3_bucket}/{config.s3_raw_prefix}")


def snowflake_init_command(_args: argparse.Namespace) -> None:
    from market_price_warehouse.warehouse.snowflake import init_database

    init_database(get_config())
    print("Snowflake database objects initialized.")


def snowflake_load_command(args: argparse.Namespace) -> None:
    from market_price_warehouse.warehouse.snowflake import load_prices_to_raw

    config = get_config()
    run_date = parse_run_date(args.run_date)
    prices = read_processed_prices(config.local_processed_dir, run_date)
    success, rows = load_prices_to_raw(config, prices, run_date)
    print(f"Snowflake load success={success}, rows={rows}")


def check_env_command(_args: argparse.Namespace) -> None:
    config = get_config()
    checks = {
        "AWS_REGION": config.aws_region,
        "S3_BUCKET": config.s3_bucket,
        "S3_RAW_PREFIX": config.s3_raw_prefix,
        "SNOWFLAKE_ACCOUNT": config.snowflake_account,
        "SNOWFLAKE_USER": config.snowflake_user,
        "SNOWFLAKE_PASSWORD": config.snowflake_password,
        "SNOWFLAKE_ROLE": config.snowflake_role,
        "SNOWFLAKE_WAREHOUSE": config.snowflake_warehouse,
        "SNOWFLAKE_DATABASE": config.snowflake_database,
        "SNOWFLAKE_SCHEMA": config.snowflake_schema,
    }
    placeholders = {"", "your_account", "your_user", "your_password", "your-market-price-raw-bucket"}
    has_error = False
    for key, value in checks.items():
        status = "OK"
        if value in placeholders or str(value).startswith("your_"):
            status = "MISSING"
            has_error = True
        display = "***SET***" if "PASSWORD" in key and status == "OK" else status
        print(f"{key}: {display}")
    if has_error:
        raise SystemExit("Fill missing values in .env before running cloud commands.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Indonesia market price warehouse CLI")
    subparsers = parser.add_subparsers(required=True)

    scrape = subparsers.add_parser("scrape")
    scrape.add_argument("--sources", default="bapanas,bapanas_producer,pihps,sp2kp")
    scrape.add_argument("--run-date")
    scrape.set_defaults(func=scrape_command)

    upload_s3 = subparsers.add_parser("upload-s3")
    upload_s3.add_argument("--run-date")
    upload_s3.set_defaults(func=upload_s3_command)

    snowflake_init = subparsers.add_parser("snowflake-init")
    snowflake_init.set_defaults(func=snowflake_init_command)

    snowflake_load = subparsers.add_parser("snowflake-load")
    snowflake_load.add_argument("--run-date")
    snowflake_load.set_defaults(func=snowflake_load_command)

    check_env = subparsers.add_parser("check-env")
    check_env.set_defaults(func=check_env_command)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
