from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd

from market_price_warehouse.models import RawScrapeResult
from market_price_warehouse.normalization import normalize_records


def raw_result_path(base_dir: Path, result: RawScrapeResult, run_date: date) -> Path:
    return base_dir / result.source / f"run_date={run_date.isoformat()}" / "raw_response.txt"


def audit_path(base_dir: Path, run_date: date) -> Path:
    return base_dir / "audit" / f"run_date={run_date.isoformat()}" / "scrape_audit.jsonl"


def processed_prices_path(base_dir: Path, run_date: date) -> Path:
    return base_dir / f"run_date={run_date.isoformat()}" / "market_prices.csv"


def write_scrape_results(
    raw_dir: Path,
    processed_dir: Path,
    run_date: date,
    results: list[RawScrapeResult],
) -> tuple[Path, Path]:
    audit_file = audit_path(raw_dir, run_date)
    audit_file.parent.mkdir(parents=True, exist_ok=True)

    with audit_file.open("w", encoding="utf-8") as audit_handle:
        for result in results:
            raw_file = raw_result_path(raw_dir, result, run_date)
            raw_file.parent.mkdir(parents=True, exist_ok=True)
            raw_file.write_text(result.raw_text, encoding="utf-8")
            audit_handle.write(json.dumps(result.audit_row(), ensure_ascii=False) + "\n")

    records = [record for result in results for record in result.records]
    prices = normalize_records(records)
    prices_file = processed_prices_path(processed_dir, run_date)
    prices_file.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(prices_file, index=False)
    return prices_file, audit_file


def read_processed_prices(processed_dir: Path, run_date: date) -> pd.DataFrame:
    prices_file = processed_prices_path(processed_dir, run_date)
    return pd.read_csv(prices_file, parse_dates=["observed_date"])
