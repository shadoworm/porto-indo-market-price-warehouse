from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from market_price_warehouse.models import RawScrapeResult


class MarketPriceScraper(ABC):
    source_name: str

    @abstractmethod
    def fetch(self, run_date: date) -> RawScrapeResult:
        """Fetch raw public data and return parsed records plus audit metadata."""
