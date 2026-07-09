from __future__ import annotations

import ast
from pathlib import Path


def test_airflow_dag_file_is_valid_python() -> None:
    dag_file = Path("airflow/dags/market_price_pipeline.py")
    ast.parse(dag_file.read_text(encoding="utf-8"))
