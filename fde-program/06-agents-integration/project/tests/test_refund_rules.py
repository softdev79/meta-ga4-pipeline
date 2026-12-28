"""Every rule with its edges. The clause numbers are those of the policies in Module 5."""
from datetime import date, timedelta

import pytest

from agent.refund_rules import Facts, decide, money

TODAY = date(2026, 12, 20)


def facts(status="delivered", paid=400_000, total=400_000, delivered=2, late=3, refunds=(), moved=2, parcel="delivered", customer_refunds=0, lines=None):
    order = {"id": 1, "status": status, "paid_paise": paid, "total_paise": total, "payment_method": "upi",
             "refunds": [{"amount_paise": a, "status": "requested"} for a in refunds],
             "lines": lines or [{"sku": "MR-ELE-0155", "name": "Speaker", "quantity": 1, "unit_price_paise": total, "discount_pct": 0}]}
    on = TODAY - timedelta(days=delivered) if delivered is not None else None
    promised = on - timedelta(days=late) if on else TODAY
    return Facts(order, promised, on, TODAY - timedelta(days=moved), parcel, customer_refunds, TODAY)


@pytest.mark.parametrize("late,allowed", [(0, False), (1, False), (2, True), (5, True)])
def test_refunds_3_1_two_days_late(late, allowed):
    assert decide("late_delivery", facts(late=late)).allowed is allowed


@pytest.mark.parametrize("total,amount", [(400_000, 40_000), (500_000, 50_000), (900_000, 50_000), (49_999, 4_999)])
def test_refunds_3_1_ten_percent_but_at_most_500_rupees(total, amount):
    assert decide("late_delivery", facts(paid=total, total=total)).amount_paise == amount


@pytest.mark.parametrize("delivered,allowed", [(7, True), (8, False)])
def test_refunds_3_2_ask_within_seven_days(delivered, allowed):
    assert decide("late_delivery", facts(delivered=delivered)).allowed is allowed


def test_refunds_3_3_only_once():
    assert "only once" in decide("late_delivery", facts(refunds=(40_000,))).because


@pytest.mark.parametrize("delivered,photo,allowed", [(2, True, True), (3, True, False), (1, None, False), (1, False, False)])
def test_damaged_1_1_report_within_48_hours_with_a_photo(delivered, photo, allowed):
    assert decide("damaged", facts(delivered=delivered), has_photo=photo).allowed is allowed


def test_damaged_1_2_no_photo_below_500_rupees():
    assert decide("damaged", facts(paid=49_900, total=49_900), has_photo=None).amount_paise == 49_900


def test_damaged_item_of_an_order_with_two_items():
    lines = [{"sku": "A", "name": "Kurta", "quantity": 2, "unit_price_paise": 80_000, "discount_pct": 10}, {"sku": "B", "name": "Pan", "quantity": 1, "unit_price_paise": 240_000, "discount_pct": 0}]
    assert "Which item" in decide("damaged", facts(lines=lines), has_photo=True).question
    assert decide("damaged", facts(lines=lines), sku="A", has_photo=True).amount_paise == 144_000  # 2 x 800 minus 10%
    assert not decide("damaged", facts(lines=lines), sku="C", has_photo=True).allowed


@pytest.mark.parametrize("parcel,moved,allowed", [("lost", 1, True), ("on the way", 6, False), ("on the way", 7, True)])
def test_shipping_5_3_lost_after_seven_days(parcel, moved, allowed):
    decision = decide("lost", facts(status="shipped", delivered=None, parcel=parcel, moved=moved))
    assert decision.allowed is allowed and (not allowed or decision.amount_paise == 400_000)


@pytest.mark.parametrize("total,approver", [(200_000, "support"), (200_001, "manager"), (2_500_000, "manager"), (2_500_001, "finance")])
def test_limits_1_who_may_approve(total, approver):
    assert decide("cancelled", facts(status="cancelled", paid=total, total=total)).approver == approver


def test_limits_count_the_whole_order_not_one_refund():
    assert decide("cancelled", facts(status="cancelled", paid=300_000, total=300_000, refunds=(150_000,))).approver == "manager"


@pytest.mark.parametrize("refunds,approver", [(3, "support"), (4, "manager"), (None, "manager")])
def test_limits_2_1_many_refunds_or_no_information(refunds, approver):
    assert decide("late_delivery", facts(customer_refunds=refunds)).approver == approver


def test_nothing_left_to_refund():
    assert not decide("cancelled", facts(status="cancelled", paid=0)).allowed
    assert not decide("returned", facts(status="returned", refunds=(400_000,))).allowed


def test_money_is_written_the_indian_way():
    assert [money(x) for x in (5, 40_990, 100_000, 12_345_678, 123_456_789_00)] == ["₹0.05", "₹409.90", "₹1,000", "₹1,23,456.78", "₹12,34,56,789"]
