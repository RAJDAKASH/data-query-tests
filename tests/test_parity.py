"""The layer must return what the sources hold."""

from collections import defaultdict
from decimal import Decimal

from conftest import CUSTOMERS, ORDERS, REGIONS


def test_customers_match_source(layer):
    assert layer.query("SELECT * FROM customers ORDER BY id") == CUSTOMERS


def test_orders_match_source(layer):
    assert layer.query("SELECT * FROM orders ORDER BY order_id") == ORDERS


def test_join_across_all_three_sources(layer):
    region_of = {cid: dict(REGIONS).get(code) for cid, _, code in CUSTOMERS}
    expected = defaultdict(Decimal)
    for _, customer_id, amount, _ in ORDERS:
        if region_of[customer_id] and amount is not None:
            expected[region_of[customer_id]] += amount

    rows = layer.query(
        "SELECT r.label, sum(o.amount) FROM orders o "
        "JOIN customers c ON c.id = o.customer_id "
        "JOIN regions r ON r.code = c.region_code GROUP BY r.label"
    )
    assert dict(rows) == expected


def test_decimals_stay_exact(layer):
    assert layer.query("SELECT sum(amount) FROM orders WHERE customer_id = 1") == [(Decimal("0.30"),)]


def test_left_join_keeps_customers_without_orders(layer):
    rows = layer.query(
        "SELECT c.id FROM customers c LEFT JOIN orders o ON o.customer_id = c.id "
        "WHERE o.order_id IS NULL"
    )
    assert rows == [(4,)]


def test_month_boundary(layer):
    rows = layer.query(
        "SELECT order_id FROM orders WHERE ordered_at >= TIMESTAMP '2026-01-01' "
        "AND ordered_at < TIMESTAMP '2026-02-01' ORDER BY order_id"
    )
    assert rows == [(101,), (102,)]
