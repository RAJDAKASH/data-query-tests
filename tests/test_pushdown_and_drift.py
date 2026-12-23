"""Filters should run at the source, and schema changes should fail loudly."""

import duckdb
import pytest
from conftest import ORDERS, write_orders

from querylayer import QueryLayer


def test_parquet_scan_gets_the_filter_and_only_needed_columns(layer):
    plan = layer.explain("SELECT order_id FROM orders WHERE customer_id = 1")
    scan = plan[plan.index("PARQUET"):]
    assert "customer_id=1" in scan.replace(" ", "")
    assert "amount" not in scan
    assert "ordered_at" not in scan


def test_renamed_column_fails_when_connecting(sources):
    write_orders(sources.orders, ORDERS, amount_column="total")
    with pytest.raises(duckdb.BinderException, match="amount"):
        QueryLayer(sources.crm, sources.orders, sources.regions)


def test_column_renamed_later_fails_instead_of_returning_nulls(layer, sources):
    write_orders(sources.orders, ORDERS, amount_column="total")
    with pytest.raises(duckdb.Error):
        layer.query("SELECT amount FROM orders")


def test_missing_source_fails_the_query(layer, sources):
    sources.orders.unlink()
    with pytest.raises(duckdb.Error):
        layer.query("SELECT count(*) FROM orders")
