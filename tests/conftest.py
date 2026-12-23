"""Builds made-up source files. The Python rows below are the expected truth."""

import csv
import sqlite3
from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace

import duckdb
import pytest

from querylayer import QueryLayer

CUSTOMERS = [
    (1, "Asha", "S"),
    (2, "Zoë", "N"),
    (3, "राज", "S"),
    (4, "No Orders", "N"),
    (5, "No Region", None),
]
ORDERS = [
    (101, 1, Decimal("0.10"), datetime(2026, 1, 1, 0, 0)),
    (102, 1, Decimal("0.20"), datetime(2026, 1, 31, 23, 59, 59)),
    (103, 2, Decimal("99999999.99"), datetime(2026, 2, 1, 0, 0)),
    (104, 3, None, datetime(2026, 2, 2, 12, 0)),
    (105, 5, Decimal("15.00"), datetime(2026, 2, 3, 12, 0)),
]
REGIONS = [("S", "South"), ("N", "North")]


def write_orders(path, rows, amount_column="amount"):
    con = duckdb.connect()
    con.execute(
        f"CREATE TABLE o (order_id INTEGER, customer_id INTEGER, "
        f"{amount_column} DECIMAL(12,2), ordered_at TIMESTAMP)"
    )
    con.executemany("INSERT INTO o VALUES (?, ?, ?, ?)", rows)
    con.execute(f"COPY o TO '{path}' (FORMAT parquet)")
    con.close()


@pytest.fixture
def sources(tmp_path):
    crm, orders, regions = tmp_path / "crm.db", tmp_path / "orders.parquet", tmp_path / "regions.csv"
    con = sqlite3.connect(crm)
    con.execute("CREATE TABLE customers (id INTEGER, name TEXT, region_code TEXT)")
    con.executemany("INSERT INTO customers VALUES (?, ?, ?)", CUSTOMERS)
    con.commit()
    con.close()
    write_orders(orders, ORDERS)
    with regions.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([("code", "label"), *REGIONS])
    return SimpleNamespace(crm=crm, orders=orders, regions=regions)


@pytest.fixture
def layer(sources):
    layer = QueryLayer(sources.crm, sources.orders, sources.regions)
    yield layer
    layer.close()
