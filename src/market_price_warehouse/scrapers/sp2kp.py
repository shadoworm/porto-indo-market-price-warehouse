from __future__ import annotations

import re
from datetime import date

import requests
from bs4 import BeautifulSoup

from market_price_warehouse.models import RawScrapeResult, utc_now
from market_price_warehouse.normalization import build_price_record, clean_text
from market_price_warehouse.scrapers.base import MarketPriceScraper


class SP2KPScraper(MarketPriceScraper):
    source_name = "sp2kp"
    url = "https://sp2kp.kemendag.go.id/"

    def __init__(self, user_agent: str, timeout_seconds: int = 30) -> None:
        self.user_agent = user_agent
        self.timeout_seconds = timeout_seconds

    def fetch(self, run_date: date) -> RawScrapeResult:
        try:
            response = requests.get(
                self.url,
                headers={"User-Agent": self.user_agent},
                timeout=self.timeout_seconds,
            )
            raw_text = response.text
            records = parse_sp2kp_html(raw_text, run_date)
            return RawScrapeResult(
                source=self.source_name,
                requested_url=self.url,
                fetched_at=utc_now(),
                status_code=response.status_code,
                content_type=response.headers.get("content-type", ""),
                raw_text=raw_text,
                records=records,
            )
        except requests.RequestException as exc:
            return RawScrapeResult(
                source=self.source_name,
                requested_url=self.url,
                fetched_at=utc_now(),
                status_code=0,
                content_type="",
                raw_text="",
                records=[],
                error_message=str(exc),
            )


def parse_sp2kp_html(html: str, observed_date: date):
    soup = BeautifulSoup(html, "html.parser")
    text = clean_text(soup.get_text(" "))
    snippets = re.findall(
        r"(?P<commodity>[A-Za-zÀ-ÿ\s]+?)\s+(?:kg|liter|lt|butir)?\s+Rp?\s*(?P<price>\d{1,3}(?:[.]\d{3})+)",
        text,
    )
    records = []
    for commodity, price in snippets:
        commodity = clean_text(commodity)
        if len(commodity) < 4:
            continue
        record = build_price_record(
            source="sp2kp",
            observed_date=observed_date,
            region_name="Indonesia",
            market_name="SP2KP Nasional",
            commodity_name=commodity,
            unit="kg",
            price_text=price,
        )
        if record:
            records.append(record)
    return records
