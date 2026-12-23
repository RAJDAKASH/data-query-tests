"""Data must stay in the sources, and the sources must stay untouched."""

import hashlib
import sqlite3
from datetime import datetime
from decimal import Decimal

import duckdb
import pytest
from conftest import ORDERS, write_orders


def test_layer_stores_no_tables_of_its_own(layer):
    layer.query("SELECT count(*) FROM orders JOIN customers ON id = customer_id")
    assert layer.query("SELECT table_name FROM duckdb_tables() WHERE database_name <> 'crm'") == []


def test_new_sqlite_row_is_visible_at_once(layer, sources):
    assert layer.query("SELECT count(*) FROM customers") == [(5,)]
    con = sqlite3.connect(sources.crm)
    con.execute("INSERT INTO customers VALUES (6, 'Late', 'S')")
    con.commit()
    con.close()
    assert layer.query("SELECT count(*) FROM customers") == [(6,)]


def test_replaced_parquet_file_is_visible_at_once(layer, sources):
    assert layer.query("SELECT count(*) FROM orders") == [(5,)]
    write_orders(sources.orders, [*ORDERS, (106, 1, Decimal("1.00"), datetime(2026, 3, 1))])
    assert layer.query("SELECT count(*) FROM orders") == [(6,)]


def test_queries_do_not_change_source_files(layer, sources):
    def digests():
        return [hashlib.sha256(p.read_bytes()).hexdigest() for p in vars(sources).values()]

    before = digests()
    layer.query("SELECT * FROM orders, customers, regions")
    assert digests() == before


def test_source_database_is_read_only(layer):
    with pytest.raises(duckdb.Error, match="read-only"):
        layer.query("DELETE FROM crm.customers")
