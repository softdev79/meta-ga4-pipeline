"""The tests for day 9. Put your report.py next to this file and run:  python -m pytest -q"""
from pathlib import Path

from report import problem, read_orders, totals

ORDERS = Path(__file__).with_name("orders.csv")
GOOD = {"order": "1", "customer": "Anita", "product": "Kettle", "pieces": "2", "price": "899", "warehouse": "Bhiwandi"}


def test_a_good_line_has_no_problem():
    assert problem(GOOD) is None


def test_a_word_is_not_a_number():
    assert "two" in problem({**GOOD, "pieces": "two"})


def test_nobody_orders_minus_one():
    assert problem({**GOOD, "pieces": "-1"})


def test_a_parcel_needs_a_warehouse():
    assert problem({**GOOD, "warehouse": ""})


def test_no_line_gets_lost():
    good, bad = read_orders(ORDERS)
    assert len(good) + len(bad) == 30
    assert len(bad) == 3


def test_rupees_for_each_warehouse():
    orders = [{"warehouse": "Bhiwandi", "pieces": 2, "price": 100}, {"warehouse": "Gurugram", "pieces": 1, "price": 50}, {"warehouse": "Bhiwandi", "pieces": 1, "price": 7}]
    assert totals(orders) == {"Bhiwandi": 207, "Gurugram": 50}
