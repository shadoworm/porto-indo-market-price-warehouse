from __future__ import annotations

import re
from datetime import date

import requests
from bs4 import BeautifulSoup

from market_price_warehouse.models import PriceRecord, RawScrapeResult, utc_now
from market_price_warehouse.normalization import clean_text, parse_idr_price
from market_price_warehouse.scrapers.base import MarketPriceScraper


MONTHS_ID = {
    "Januari": 1,
    "Februari": 2,
    "Maret": 3,
    "April": 4,
    "Mei": 5,
    "Juni": 6,
    "Juli": 7,
    "Agustus": 8,
    "September": 9,
    "Oktober": 10,
    "November": 11,
    "Desember": 12,
}

MONTH_PATTERN = "|".join(MONTHS_ID)
PUBLICATION_ROW_RE = re.compile(
    rf"(?P<commodity>[A-Za-zÀ-ÿ0-9()./\-\s]+?)\s+"
    rf"(?P<year>20\d{{2}})\s+"
    rf"(?P<month>{MONTH_PATTERN})\s+"
    rf"(?P<price>Rp\s?\d{{1,3}}(?:,\d{{3}})+|-)",
)


class BapanasNationalScraper(MarketPriceScraper):
    source_name = "bapanas_national"
    url = "https://data.badanpangan.go.id/datasetpublications/ene/rata-rata-harga-pangan-bulanan-konsumen-nasional"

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
            records = parse_bapanas_national_html(
                raw_text,
                run_date,
                source_name=self.source_name,
                market_name="Bapanas Konsumen Nasional",
            )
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


class BapanasProducerNationalScraper(BapanasNationalScraper):
    source_name = "bapanas_producer_national"
    url = "https://data.badanpangan.go.id/datasetpublications/3iw/rata-rata-harga-pangan-bulanan-produsen-nasional"

    def fetch(self, run_date: date) -> RawScrapeResult:
        try:
            response = requests.get(
                self.url,
                headers={"User-Agent": self.user_agent},
                timeout=self.timeout_seconds,
            )
            raw_text = response.text
            records = parse_bapanas_national_html(
                raw_text,
                run_date,
                source_name=self.source_name,
                market_name="Bapanas Produsen Nasional",
            )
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


def parse_bapanas_national_html(
    html: str,
    run_date: date,
    source_name: str = "bapanas_national",
    market_name: str = "Bapanas Konsumen Nasional",
) -> list[PriceRecord]:
    soup = BeautifulSoup(html, "html.parser")
    table_records = parse_bapanas_table(soup, run_date, source_name, market_name)
    if table_records:
        return table_records

    text = clean_text(soup.get_text(" "))
    text = text.replace("Komoditas Tahun Bulan Harga", " ")
    records: list[PriceRecord] = []

    for match in PUBLICATION_ROW_RE.finditer(text):
        price = parse_idr_price(match.group("price"))
        if price is None:
            continue

        observed_date = date(
            int(match.group("year")),
            MONTHS_ID[match.group("month")],
            1,
        )
        if observed_date > run_date:
            continue

        commodity = clean_text(match.group("commodity"))
        if commodity.lower().startswith("komoditas"):
            continue

        records.append(
            PriceRecord(
                source=source_name,
                observed_date=observed_date,
                region_name="Indonesia",
                market_name=market_name,
                commodity_name=commodity,
                unit=infer_unit(commodity),
                price_idr=price,
            )
        )

    return records


def parse_bapanas_table(
    soup: BeautifulSoup,
    run_date: date,
    source_name: str,
    market_name: str,
) -> list[PriceRecord]:
    table = soup.find("table")
    if not table:
        return []

    records: list[PriceRecord] = []
    for row in table.find_all("tr"):
        cells = [clean_text(cell.get_text(" ", strip=True)) for cell in row.find_all(["th", "td"])]
        if len(cells) < 4 or cells[:4] == ["Komoditas", "Tahun", "Bulan", "Harga"]:
            continue

        commodity, year_text, month_text, price_text = cells[:4]
        if month_text not in MONTHS_ID or not year_text.isdigit():
            continue

        price = parse_idr_price(price_text)
        if price is None:
            continue

        observed_date = date(int(year_text), MONTHS_ID[month_text], 1)
        if observed_date > run_date:
            continue

        records.append(
            PriceRecord(
                source=source_name,
                observed_date=observed_date,
                region_name="Indonesia",
                market_name=market_name,
                commodity_name=commodity,
                unit=infer_unit(commodity),
                price_idr=price,
            )
        )

    return records


def infer_unit(commodity_name: str) -> str:
    lowered = commodity_name.lower()
    if "minyak" in lowered:
        return "liter"
    if "telur" in lowered:
        return "kg"
    return "kg"
