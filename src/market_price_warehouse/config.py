from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional convenience dependency
    def load_dotenv() -> bool:
        return False


load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    environment: str
    local_raw_dir: Path
    local_processed_dir: Path
    scrape_rate_limit_seconds: float
    scrape_user_agent: str
    aws_profile: str | None
    aws_region: str
    s3_bucket: str
    s3_raw_prefix: str
    snowflake_account: str
    snowflake_user: str
    snowflake_password: str
    snowflake_role: str
    snowflake_warehouse: str
    snowflake_database: str
    snowflake_schema: str


def get_config() -> AppConfig:
    return AppConfig(
        environment=os.getenv("ENVIRONMENT", "dev"),
        local_raw_dir=Path(os.getenv("LOCAL_RAW_DIR", "data/raw")),
        local_processed_dir=Path(os.getenv("LOCAL_PROCESSED_DIR", "data/processed")),
        scrape_rate_limit_seconds=float(os.getenv("SCRAPE_RATE_LIMIT_SECONDS", "2")),
        scrape_user_agent=os.getenv(
            "SCRAPE_USER_AGENT",
            "AlanDataPortfolioBot/0.1 (+portfolio project; respectful public data collection)",
        ),
        aws_profile=os.getenv("AWS_PROFILE") or None,
        aws_region=os.getenv("AWS_REGION", "ap-southeast-1"),
        s3_bucket=os.getenv("S3_BUCKET", ""),
        s3_raw_prefix=os.getenv("S3_RAW_PREFIX", "raw/market_prices"),
        snowflake_account=os.getenv("SNOWFLAKE_ACCOUNT", ""),
        snowflake_user=os.getenv("SNOWFLAKE_USER", ""),
        snowflake_password=os.getenv("SNOWFLAKE_PASSWORD", ""),
        snowflake_role=os.getenv("SNOWFLAKE_ROLE", "SYSADMIN"),
        snowflake_warehouse=os.getenv("SNOWFLAKE_WAREHOUSE", "WH_XS_MARKET_PRICE"),
        snowflake_database=os.getenv("SNOWFLAKE_DATABASE", "INDO_MARKET_PRICE"),
        snowflake_schema=os.getenv("SNOWFLAKE_SCHEMA", "RAW"),
    )
