import pytest
from pydantic import ValidationError

from conftest import order
from meridian_ingest.models import Order, Stock
from meridian_ingest.pipeline import explain


def test_a_good_order_becomes_clean_types():
    record = Order.model_validate(order(1))
    assert (record.order_id, record.status, record.payment_method, record.total_paise) == (1, "placed", "upi", 233820)
    assert record.lines[0].total_paise == 233820


def test_every_reason_is_reported_not_just_the_first():
    bad = order(1, ORD_DT="00/00/0000", ORD_STAT="??", lines=[{"LINE_NO": 1, "PROD_CD": "SKU1", "QTY": -2, "UNIT_PRC": "10", "DISC_PCT": 0}])
    with pytest.raises(ValidationError) as caught:
        Order.model_validate(bad)
    reasons = " | ".join(explain(caught.value))
    assert "unreadable date" in reasons and "unknown order status" in reasons and "QTY" in reasons


def test_total_must_match_the_lines():
    with pytest.raises(ValidationError, match="does not match lines"):
        Order.model_validate(order(1, TOT_AMT="9999.00"))


def test_an_order_without_lines_is_refused():
    with pytest.raises(ValidationError):
        Order.model_validate(order(1, lines=[]))


def test_reserved_stock_cannot_exceed_what_is_on_the_shelf():
    with pytest.raises(ValidationError, match="more than on hand"):
        Stock.model_validate({"WH_CD": "BLR", "PROD_CD": "SKU1", "QTY_ON_HAND": 3, "QTY_RSVD": 4, "ROW_VER": 1})
