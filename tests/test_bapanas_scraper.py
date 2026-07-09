from __future__ import annotations

from datetime import date

from market_price_warehouse.scrapers.bapanas import parse_bapanas_national_html


def test_parse_bapanas_national_html_extracts_historical_monthly_rows() -> None:
    html = """
    <html><body>
      Komoditas Tahun Bulan Harga
      Beras Premium 2021 Januari Rp12,319
      Cabai Rawit Merah 2021 Februari Rp74,037
      Minyak Goreng Curah 2022 Januari -
    </body></html>
    """

    records = parse_bapanas_national_html(html, date(2026, 7, 7))

    assert len(records) == 2
    assert records[0].source == "bapanas_national"
    assert records[0].observed_date == date(2021, 1, 1)
    assert records[0].price_idr == 12319
    assert records[1].commodity_name == "Cabai Rawit Merah"
