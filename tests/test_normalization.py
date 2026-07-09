from __future__ import annotations

from datetime import date

from market_price_warehouse.models import PriceRecord
from market_price_warehouse.normalization import normalize_records, parse_idr_price


def test_parse_idr_price_handles_indonesian_thousands_separator() -> None:
    assert parse_idr_price("Rp 13.819") == 13819
    assert parse_idr_price("74,000") == 74000


def test_normalize_records_deduplicates_business_key() -> None:
    records = [
        PriceRecord("bapanas_national", date(2026, 7, 7), "Indonesia", "Pasar A", "Beras", "kg", 13800),
        PriceRecord("bapanas_national", date(2026, 7, 7), "Indonesia", "Pasar A", "Beras", "kg", 13800),
    ]

    frame = normalize_records(records)

    assert len(frame) == 1
    assert frame.iloc[0]["price_idr"] == 13800
