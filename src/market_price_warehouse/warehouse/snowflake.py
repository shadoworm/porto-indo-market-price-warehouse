from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

from market_price_warehouse.config import AppConfig


def connect(
    config: AppConfig,
    *,
    include_database: bool = True,
    include_warehouse: bool = True,
):
    connection_args = {
        "account": config.snowflake_account,
        "user": config.snowflake_user,
        "password": config.snowflake_password,
        "role": config.snowflake_role,
    }
    if include_warehouse:
        connection_args["warehouse"] = config.snowflake_warehouse
    if include_database:
        connection_args["database"] = config.snowflake_database
        connection_args["schema"] = config.snowflake_schema
    return snowflake.connector.connect(**connection_args)


def init_database(config: AppConfig, sql_path: Path = Path("sql/init_snowflake.sql")) -> None:
    sql = sql_path.read_text(encoding="utf-8")
    statements = [statement.strip() for statement in sql.split(";") if statement.strip()]
    with connect(config, include_database=False, include_warehouse=False) as connection:
        cursor = connection.cursor()
        try:
            for statement in statements:
                cursor.execute(statement)
        finally:
            cursor.close()


def load_prices_to_raw(config: AppConfig, prices: pd.DataFrame, load_run_date: date) -> tuple[bool, int]:
    if prices.empty:
        return True, 0

    load_frame = prices.copy()
    load_frame.insert(1, "load_run_date", load_run_date)
    load_frame.columns = [column.upper() for column in load_frame.columns]
    load_frame["LOAD_RUN_DATE"] = pd.to_datetime(load_frame["LOAD_RUN_DATE"]).dt.date
    load_frame["OBSERVED_DATE"] = pd.to_datetime(load_frame["OBSERVED_DATE"]).dt.date

    with connect(config) as connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                f"delete from {config.snowflake_database}.RAW.MARKET_PRICES "
                "where LOAD_RUN_DATE = %s",
                (load_run_date,),
            )
        finally:
            cursor.close()

        success, _chunks, rows, _output = write_pandas(
            conn=connection,
            df=load_frame,
            table_name="MARKET_PRICES",
            database=config.snowflake_database,
            schema="RAW",
            auto_create_table=False,
            overwrite=False,
        )
    return bool(success), int(rows)
