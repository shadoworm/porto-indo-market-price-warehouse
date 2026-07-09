from __future__ import annotations

import re
import unicodedata
from datetime import date

import pandas as pd

from market_price_warehouse.models import PriceRecord


PRICE_RE = re.compile(r"(?P<price>\d{1,3}(?:[.,]\d{3})+|\d+)")


def clean_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value or "")
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def parse_idr_price(value: str) -> int | None:
    if not value:
        return None
    match = PRICE_RE.search(value.replace("Rp", "").replace("rp", ""))
    if not match:
        return None
    digits = re.sub(r"[^\d]", "", match.group("price"))
    if not digits:
        return None
    return int(digits)


def normalize_records(records: list[PriceRecord]) -> pd.DataFrame:
    rows = [record.to_dict() for record in records if record.price_idr > 0]
    columns = [
        "source",
        "observed_date",
        "region_name",
        "market_name",
        "commodity_name",
        "unit",
        "price_idr",
    ]
    frame = pd.DataFrame(rows, columns=columns)
    if frame.empty:
        return frame

    for column in ["source", "region_name", "market_name", "commodity_name", "unit"]:
        frame[column] = frame[column].map(clean_text)

    frame["observed_date"] = pd.to_datetime(frame["observed_date"]).dt.date
    frame["price_idr"] = frame["price_idr"].astype("int64")
    frame = frame.drop_duplicates(
        subset=["source", "observed_date", "region_name", "market_name", "commodity_name"]
    ).sort_values(["observed_date", "source", "region_name", "commodity_name"])
    return frame


def build_price_record(
    *,
    source: str,
    observed_date: date,
    region_name: str,
    market_name: str,
    commodity_name: str,
    unit: str,
    price_text: str,
) -> PriceRecord | None:
    price = parse_idr_price(price_text)
    if price is None:
        return None
    return PriceRecord(
        source=source,
        observed_date=observed_date,
        region_name=clean_text(region_name),
        market_name=clean_text(market_name),
        commodity_name=clean_text(commodity_name),
        unit=clean_text(unit or "kg"),
        price_idr=price,
    )
