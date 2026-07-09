from __future__ import annotations

from datetime import date

from market_price_warehouse.ingestion.s3 import build_s3_key


def test_build_s3_key_partitions_by_source_and_date() -> None:
    key = build_s3_key(
        "raw/market_prices",
        "pihps",
        date(2026, 7, 7),
        "raw_response.txt",
    )

    assert key == "raw/market_prices/source=pihps/run_date=2026-07-07/raw_response.txt"
