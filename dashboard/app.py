from __future__ import annotations

import os
import re
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROCESSED_DIR = Path("data/processed")


def get_setting(name: str, default: str | None = None) -> str:
    if name in os.environ:
        return os.environ[name]
    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except FileNotFoundError:
        pass
    if default is not None:
        return default
    raise KeyError(name)


@st.cache_data(ttl=300)
def load_latest_local_data() -> pd.DataFrame:
    candidates = sorted(PROCESSED_DIR.glob("run_date=*/market_prices.csv"), reverse=True)
    if not candidates:
        st.error(
            "No local processed data found. Run `market-price scrape --sources "
            "bapanas,bapanas_producer,pihps,sp2kp --run-date 2026-07-07` first."
        )
        st.stop()
    return pd.read_csv(candidates[0], parse_dates=["observed_date"])


@st.cache_data(ttl=300)
def load_snowflake_data() -> pd.DataFrame:
    import snowflake.connector

    connection = snowflake.connector.connect(
        account=get_setting("SNOWFLAKE_ACCOUNT"),
        user=get_setting("SNOWFLAKE_USER"),
        password=get_setting("SNOWFLAKE_PASSWORD"),
        role=get_setting("SNOWFLAKE_ROLE", "SYSADMIN"),
        warehouse=get_setting("SNOWFLAKE_WAREHOUSE", "WH_XS_MARKET_PRICE"),
        database=get_setting("SNOWFLAKE_DATABASE", "INDO_MARKET_PRICE"),
        schema=get_setting("SNOWFLAKE_SCHEMA", "MARTS"),
    )
    query = """
        select
            f.date_key as observed_date,
            s.source,
            s.source_label,
            s.source_layer,
            r.region_name,
            r.market_name,
            c.commodity_name,
            c.unit,
            f.price_idr
        from marts.fact_daily_prices f
        join marts.dim_source s using (source_key)
        join marts.dim_region r using (region_key)
        join marts.dim_commodity c using (commodity_key)
    """
    try:
        return pd.read_sql(query, connection)
    finally:
        connection.close()


def load_data() -> pd.DataFrame:
    source = get_setting("STREAMLIT_SOURCE", "local")
    if source == "snowflake":
        return load_snowflake_data()
    return load_latest_local_data()


def enrich_prices(prices: pd.DataFrame) -> pd.DataFrame:
    enriched = prices.copy()
    enriched.columns = [column.lower() for column in enriched.columns]
    if "source_label" not in enriched.columns:
        enriched["source_label"] = enriched["source"]
    if "source_layer" not in enriched.columns:
        enriched["source_layer"] = ""

    enriched["observed_date"] = pd.to_datetime(enriched["observed_date"])
    enriched["price_idr"] = pd.to_numeric(enriched["price_idr"], errors="coerce")
    enriched["price_layer"] = enriched.apply(classify_price_layer, axis=1)
    enriched["commodity_group"] = enriched["commodity_name"].map(canonical_commodity)
    return enriched.dropna(subset=["price_idr"])


def classify_price_layer(row: pd.Series) -> str:
    explicit_layer = str(row.get("source_layer", ""))
    if explicit_layer in {"Consumer", "Producer"}:
        return explicit_layer
    combined = f"{row.get('source', '')} {row.get('source_label', '')} {row.get('market_name', '')}".lower()
    if "producer" in combined or "produsen" in combined:
        return "Producer"
    return "Consumer"


def canonical_commodity(value: str) -> str:
    text = str(value)
    text = re.sub(r"\([^)]*\)", "", text)
    text = re.sub(r"\bTk\.?\s*(Petani|Penggilingan|Peternak)\b", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\bTingkat\s+(Petani|Penggilingan)\b", "", text, flags=re.IGNORECASE)
    text = text.replace("Daging Ayam Ras", "Ayam Ras")
    text = text.replace("Telur Ayam Ras", "Telur Ayam Ras")
    text = re.sub(r"\s+", " ", text).strip()
    return text.title()


def format_idr(value: float) -> str:
    return f"Rp{value:,.0f}".replace(",", ".")


st.set_page_config(
    page_title="Indonesia Market Price Warehouse",
    layout="wide",
)

prices = enrich_prices(load_data())

st.title("Indonesia Market Price Warehouse")
st.caption(
    "Public Indonesian food price intelligence across consumer and producer-side monthly data."
)

commodity_options = sorted(prices["commodity_group"].dropna().unique())
layer_options = sorted(prices["price_layer"].dropna().unique())

left_filter, right_filter = st.columns([2, 1])
with left_filter:
    selected_commodity = st.selectbox("Commodity group", commodity_options)
with right_filter:
    selected_layers = st.multiselect("Price layer", layer_options, default=layer_options)

filtered = prices[
    (prices["commodity_group"] == selected_commodity)
    & (prices["price_layer"].isin(selected_layers))
].copy()

latest_date = prices["observed_date"].max()
first_date = prices["observed_date"].min()

metric_1, metric_2, metric_3, metric_4 = st.columns(4)
metric_1.metric("Rows", f"{len(prices):,}")
metric_2.metric("Commodity groups", prices["commodity_group"].nunique())
metric_3.metric("Sources", prices["source"].nunique())
metric_4.metric("Date range", f"{first_date:%Y-%m} to {latest_date:%Y-%m}")

trend_chart = px.line(
    filtered.sort_values("observed_date"),
    x="observed_date",
    y="price_idr",
    color="price_layer",
    line_dash="source_label",
    markers=True,
    title=f"Monthly price trend: {selected_commodity}",
    labels={"price_idr": "Price (IDR)", "observed_date": "Observed month"},
)
st.plotly_chart(trend_chart, use_container_width=True)

gap_base = (
    prices.groupby(["observed_date", "commodity_group", "price_layer"], as_index=False)["price_idr"]
    .mean()
    .pivot(index=["observed_date", "commodity_group"], columns="price_layer", values="price_idr")
    .reset_index()
)
if {"Consumer", "Producer"}.issubset(gap_base.columns):
    gap_base["consumer_producer_gap_idr"] = gap_base["Consumer"] - gap_base["Producer"]
    gap_base["consumer_markup_pct"] = (
        gap_base["consumer_producer_gap_idr"] / gap_base["Producer"]
    ) * 100
    selected_gap = gap_base[gap_base["commodity_group"] == selected_commodity].copy()

    gap_metric_1, gap_metric_2, gap_metric_3 = st.columns(3)
    latest_gap = selected_gap.sort_values("observed_date").tail(1)
    if not latest_gap.empty:
        gap_metric_1.metric("Latest consumer price", format_idr(float(latest_gap["Consumer"].iloc[0])))
        gap_metric_2.metric("Latest producer price", format_idr(float(latest_gap["Producer"].iloc[0])))
        gap_metric_3.metric("Latest markup", f"{latest_gap['consumer_markup_pct'].iloc[0]:.1f}%")

    gap_chart = px.area(
        selected_gap.sort_values("observed_date"),
        x="observed_date",
        y="consumer_markup_pct",
        title=f"Consumer vs producer markup: {selected_commodity}",
        labels={"consumer_markup_pct": "Markup (%)", "observed_date": "Observed month"},
    )
    st.plotly_chart(gap_chart, use_container_width=True)

movement = prices.sort_values(["price_layer", "commodity_group", "observed_date"]).copy()
movement["previous_price_idr"] = movement.groupby(["price_layer", "commodity_group"])["price_idr"].shift(1)
movement["monthly_change_pct"] = (
    (movement["price_idr"] - movement["previous_price_idr"]) / movement["previous_price_idr"]
) * 100
volatile = movement.dropna(subset=["monthly_change_pct"]).copy()
volatile["abs_change_pct"] = volatile["monthly_change_pct"].abs()
volatile = volatile.sort_values("abs_change_pct", ascending=False)

left_table, right_table = st.columns(2)
with left_table:
    st.subheader("Most volatile observations")
    st.dataframe(
        volatile[
            [
                "observed_date",
                "price_layer",
                "commodity_group",
                "commodity_name",
                "price_idr",
                "monthly_change_pct",
            ]
        ].head(20),
        use_container_width=True,
        hide_index=True,
    )

with right_table:
    st.subheader("Data quality status")
    freshness_days = int((pd.Timestamp.today().normalize() - latest_date.normalize()).days)
    quality = pd.DataFrame(
        [
            {
                "check": "non_null_price",
                "status": "pass",
                "failed_rows": int(prices["price_idr"].isna().sum()),
            },
            {
                "check": "positive_price",
                "status": "pass",
                "failed_rows": int((prices["price_idr"] <= 0).sum()),
            },
            {
                "check": "source_coverage",
                "status": "pass",
                "failed_rows": max(0, 2 - int(prices["source"].nunique())),
            },
            {
                "check": "freshness_days",
                "status": "review" if freshness_days > 45 else "pass",
                "failed_rows": freshness_days,
            },
        ]
    )
    quality.loc[quality["failed_rows"] > 0, "status"] = quality["status"].where(
        quality["status"].eq("review"),
        "review",
    )
    st.dataframe(quality, use_container_width=True, hide_index=True)
