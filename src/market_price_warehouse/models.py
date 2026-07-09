from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, datetime, timezone
from typing import Any


@dataclass(frozen=True)
class PriceRecord:
    source: str
    observed_date: date
    region_name: str
    market_name: str
    commodity_name: str
    unit: str
    price_idr: int

    def to_dict(self) -> dict[str, Any]:
        row = asdict(self)
        row["observed_date"] = self.observed_date.isoformat()
        return row


@dataclass(frozen=True)
class RawScrapeResult:
    source: str
    requested_url: str
    fetched_at: datetime
    status_code: int
    content_type: str
    raw_text: str
    records: list[PriceRecord]
    error_message: str | None = None

    def audit_row(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "requested_url": self.requested_url,
            "fetched_at": self.fetched_at.isoformat(),
            "status_code": self.status_code,
            "content_type": self.content_type,
            "record_count": len(self.records),
            "error_message": self.error_message,
        }


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
