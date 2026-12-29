from conftest import stock_of


def test_the_server_decides_the_price_and_reserves_the_stock(api, new_order, item):
    before = stock_of(api, item)
    order = new_order(quantity=2)
    price = order["lines"][0]["unit_price_paise"]
    assert order["status"] == "placed" and order["total_paise"] == 2 * price
    after = stock_of(api, item)
    assert (after["on_hand"], after["reserved"]) == (before["on_hand"], before["reserved"] + 2)


def test_a_price_sent_by_the_client_is_refused(api, item):
    body = {"customer_id": 1, "payment_method": "upi", "lines": [{"sku": item["sku"], "quantity": 1, "unit_price_paise": 1}]}
    assert api("sofia").post("/orders", body).status_code == 422


def test_the_same_key_gives_the_same_order(api, item):
    body = {"customer_id": 1, "payment_method": "upi", "warehouse": "BLR", "lines": [{"sku": item["sku"], "quantity": 1}]}
    first, second = (api("sofia").post("/orders", body, key="tap-tap-0001") for _ in range(2))
    assert first.json()["id"] == second.json()["id"]
    assert (first.headers["idempotent-replay"], second.headers["idempotent-replay"]) == ("false", "true")
    assert stock_of(api, item)["reserved"] == item["reserved"] + 1


def test_the_same_key_for_a_different_order_is_a_mistake(api, item):
    body = {"customer_id": 1, "payment_method": "upi", "lines": [{"sku": item["sku"], "quantity": 1}]}
    api("sofia").post("/orders", body, key="tap-tap-0002")
    answer = api("sofia").post("/orders", body | {"customer_id": 2}, key="tap-tap-0002")
    assert (answer.status_code, answer.json()["code"]) == (422, "idempotency_key_reused")


def test_out_of_stock_changes_nothing_and_the_key_can_be_used_again(api, item):
    others = [r for r in api("priya").get("/stock", warehouse="BLR", limit=500).json() if r["sku"] != item["sku"] and r["for_sale"]]
    scarce = min(others, key=lambda r: r["available"])
    body = {"customer_id": 1, "payment_method": "upi", "warehouse": "BLR",
            "lines": [{"sku": item["sku"], "quantity": 1}, {"sku": scarce["sku"], "quantity": min(scarce["available"] + 1, 100)}]}
    answer = api("sofia").post("/orders", body, key="maybe-later-1")
    assert answer.json()["code"] == "out_of_stock" and answer.json()["missing"] == {"BLR": [scarce["sku"]]}
    assert stock_of(api, item)["reserved"] == item["reserved"]
    body["lines"].pop()
    assert api("sofia").post("/orders", body, key="maybe-later-1").status_code == 201


def test_the_platform_picks_a_warehouse_that_can_deliver(api, item):
    body = {"customer_id": 1, "payment_method": "upi", "lines": [{"sku": item["sku"], "quantity": 1}]}
    assert api("sofia").post("/orders", body).json()["warehouse"] in ("BLR", "BHI", "GGN")


def test_two_people_cannot_overwrite_each_other(api, paid_order):
    order = paid_order()
    move = {"to": "picking", "expected_version": order["version"]}
    assert api("arjun").post(f"/orders/{order['id']}/status", move).status_code == 200
    second = api("priya").post(f"/orders/{order['id']}/status", {"to": "cancelled", "expected_version": order["version"]})
    assert (second.status_code, second.json()["code"], second.json()["status"]) == (409, "order_changed", "picking")


def test_shipping_takes_goods_off_the_shelf(api, paid_order, item):
    order = paid_order(quantity=3)
    for to in ("picking", "packed", "shipped"):
        assert api("arjun").post(f"/orders/{order['id']}/status", {"to": to}).json()["status"] == to
    after = stock_of(api, item)
    assert (after["on_hand"], after["reserved"]) == (item["on_hand"] - 3, item["reserved"])


def test_cancelling_a_paid_order_frees_stock_and_owes_a_refund(api, paid_order, item):
    order = paid_order(quantity=2)
    answer = api("sofia").post(f"/orders/{order['id']}/status", {"to": "cancelled", "note": "changed my mind"}).json()
    assert [r["amount_paise"] for r in answer["refunds"]] == [order["total_paise"]]
    assert stock_of(api, item)["reserved"] == item["reserved"]
    assert [e["type"] for e in answer["timeline"]] == ["order.placed", "order.paid", "order.cancelled", "refund.requested"]


def test_roles(api, paid_order):
    order = paid_order()
    assert api("sofia").post(f"/orders/{order['id']}/status", {"to": "picking"}).status_code == 403
    assert api("arjun").post(f"/orders/{order['id']}/status", {"to": "cancelled"}).status_code == 403
    assert order["allowed_moves"] == ["cancelled"]
    assert api("arjun").get(f"/orders/{order['id']}").json()["allowed_moves"] == ["picking"]


def test_paging_shows_every_order_exactly_once_even_while_new_ones_arrive(api, new_order):
    seen, cursor = [], None
    while True:
        page = api("priya").get("/orders", limit=37, **({"cursor": cursor} if cursor else {})).json()
        seen += [o["id"] for o in page["items"]]
        new_order(quantity=1)  # would shift every page if we used OFFSET
        cursor = page["next_cursor"]
        if not cursor:
            break
    assert len(seen) == len(set(seen)) == 200


def test_filters(api):
    page = api("arjun").get("/orders", status="delivered", warehouse="BHI").json()["items"]
    assert page and {(o["status"], o["warehouse"]) for o in page} == {("delivered", "BHI")}
