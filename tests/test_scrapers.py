from __future__ import annotations

from datetime import date

from market_price_warehouse.scrapers.pihps import parse_pihps_html
from market_price_warehouse.scrapers.sp2kp import parse_sp2kp_html


def test_parse_pihps_html_extracts_visible_prices() -> None:
    html = "<html><body>Beras Medium Rp 13.819 Cabai Rawit Merah Rp 75.200</body></html>"

    records = parse_pihps_html(html, date(2026, 7, 7))

    assert [record.commodity_name for record in records] == ["Beras Medium", "Cabai Rawit Merah"]
    assert records[0].price_idr == 13819


def test_parse_sp2kp_html_extracts_visible_prices() -> None:
    html = "<html><body>Beras Medium kg Rp 13.900 Gula Pasir kg Rp 18.200</body></html>"

    records = parse_sp2kp_html(html, date(2026, 7, 7))

    assert len(records) == 2
    assert records[1].commodity_name == "Gula Pasir"
