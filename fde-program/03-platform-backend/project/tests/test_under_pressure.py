"""Bugs that only appear when two things happen at the same moment."""
from concurrent.futures import ThreadPoolExecutor

from conftest import stock_of


def test_thirty_buyers_ten_items(api, item):
    left = 10
    api("priya").post("/stock/adjust", {"warehouse": "BLR", "sku": item["sku"], "change": left - item["available"], "reason": "test"})
    buyer = api("sofia")
    body = {"customer_id": 1, "payment_method": "upi", "warehouse": "BLR", "lines": [{"sku": item["sku"], "quantity": 1}]}
    with ThreadPoolExecutor(30) as pool:
        codes = [f.result().status_code for f in [pool.submit(buyer.post, "/orders", body) for _ in range(30)]]
    assert (codes.count(201), codes.count(409)) == (10, 20)
    assert stock_of(api, item)["available"] == 0


def test_eight_impatient_taps_make_one_order(api, item):
    buyer = api("sofia")
    body = {"customer_id": 1, "payment_method": "upi", "warehouse": "BLR", "lines": [{"sku": item["sku"], "quantity": 1}]}
    with ThreadPoolExecutor(8) as pool:
        answers = [f.result() for f in [pool.submit(buyer.post, "/orders", body, "same-key-1") for _ in range(8)]]
    assert {a.status_code for a in answers} == {201} and len({a.json()["id"] for a in answers}) == 1


def test_two_baskets_in_opposite_order_do_not_block_each_other(api):
    rows = [r for r in api("priya").get("/stock", warehouse="BLR", limit=500).json() if r["available"] > 60 and r["for_sale"]][:2]
    buyer, skus = api("sofia"), [r["sku"] for r in rows]

    def buy(order):
        return buyer.post("/orders", {"customer_id": 1, "payment_method": "upi", "warehouse": "BLR",
                                      "lines": [{"sku": s, "quantity": 1} for s in order]}).status_code
    with ThreadPoolExecutor(12) as pool:
        assert set(pool.map(buy, [skus, skus[::-1]] * 12)) == {201}
