import pytest


@pytest.fixture
def waiting(api, new_order):
    order = new_order()
    return api("sofia").post(f"/orders/{order['id']}/payments").json()


def status(api, order_id):
    return api("sofia").get(f"/orders/{order_id}").json()["status"]


def test_asking_to_pay_twice_gives_one_payment(api, waiting):
    assert api("sofia").post(f"/orders/{waiting['order_id']}/payments").json() == waiting


def test_a_signed_message_pays_the_order(api, gateway, waiting):
    assert gateway("payment.captured", waiting["gateway_ref"], waiting["amount_paise"]).json() == {"result": "paid"}
    assert status(api, waiting["order_id"]) == "paid"


def test_the_gateway_repeats_itself_and_nothing_happens_twice(api, gateway, waiting):
    for expected in ("paid", "duplicate", "duplicate"):
        assert gateway("payment.captured", waiting["gateway_ref"], waiting["amount_paise"], event_id="evt_1").json() == {"result": expected}
    assert api("sofia").get(f"/orders/{waiting['order_id']}").json()["paid_paise"] == waiting["amount_paise"]


@pytest.mark.parametrize("signature, code", [("", "signature_missing"), ("t=1,v1=00", "signature_wrong"), ("nonsense", "signature_missing")])
def test_unsigned_messages_are_refused(api, gateway, waiting, signature, code):
    answer = gateway("payment.captured", waiting["gateway_ref"], waiting["amount_paise"], signature=signature or "x")
    assert (answer.status_code, answer.json()["code"]) == (400, code)
    assert status(api, waiting["order_id"]) == "placed"


def test_an_old_recording_is_refused(gateway, waiting):
    assert gateway("payment.captured", waiting["gateway_ref"], waiting["amount_paise"], age=3600).json()["code"] == "signature_too_old"


def test_a_wrong_amount_is_refused_and_can_be_sent_again_correctly(api, gateway, waiting):
    assert gateway("payment.captured", waiting["gateway_ref"], 100, event_id="evt_9").json()["code"] == "amount_mismatch"
    assert status(api, waiting["order_id"]) == "placed"
    assert gateway("payment.captured", waiting["gateway_ref"], waiting["amount_paise"], event_id="evt_9").json() == {"result": "paid"}


def test_money_that_arrives_after_a_cancel_goes_back(api, gateway, waiting):
    api("sofia").post(f"/orders/{waiting['order_id']}/status", {"to": "cancelled"})
    assert gateway("payment.captured", waiting["gateway_ref"], waiting["amount_paise"]).json() == {"result": "refunding"}
    order = api("sofia").get(f"/orders/{waiting['order_id']}").json()
    assert order["status"] == "cancelled" and order["refunds"][0]["amount_paise"] == waiting["amount_paise"]


def test_a_failed_payment_can_be_tried_again(api, gateway, waiting):
    assert gateway("payment.failed", waiting["gateway_ref"], waiting["amount_paise"]).json() == {"result": "recorded"}
    again = api("sofia").post(f"/orders/{waiting['order_id']}/payments").json()
    assert again["gateway_ref"] != waiting["gateway_ref"]


def test_refunds_never_exceed_what_was_paid(api, paid_order):
    order, url = paid_order(), None
    url = f"/orders/{order['id']}/refunds"
    assert api("priya").post(url, {"amount_paise": order["total_paise"] - 100, "reason": "damaged"}).status_code == 201
    answer = api("priya").post(url, {"amount_paise": 101, "reason": "damaged"})
    assert (answer.json()["code"], answer.json()["refundable_paise"]) == ("refund_too_large", 100)


def test_a_program_needs_a_named_human_to_refund(api, paid_order):
    order = paid_order()
    url, body = f"/orders/{order['id']}/refunds", {"amount_paise": 100, "reason": "late delivery"}
    assert api("sofia").post(url, body).status_code == 403
    for approver in (None, "copilot", "nobody", "arjun"):
        assert api("copilot").post(url, body | {"approved_by": approver}).json()["code"] == "approval_missing"
    assert api("copilot").post(url, body | {"approved_by": "sofia"}).json()["approved_by"] == "sofia"


def test_the_refund_is_settled_by_the_gateway(api, gateway, paid_order):
    order = paid_order()
    refund = api("priya").post(f"/orders/{order['id']}/refunds", {"amount_paise": 500, "reason": "late"}).json()
    assert gateway("refund.processed", str(refund["id"]), 500).json() == {"result": "refunded"}
    assert api("priya").get(f"/orders/{order['id']}").json()["refunds"][0]["status"] == "processed"


def test_cash_is_paid_at_the_door_and_can_be_refunded_later(api, new_order):
    order = new_order(method="cod")
    path = f"/orders/{order['id']}"
    for to in ("picking", "packed", "shipped"):
        assert api("arjun").post(f"{path}/status", {"to": to}).status_code == 200
    assert api("sofia").get(path).json()["paid_paise"] == 0
    api("arjun").post(f"{path}/status", {"to": "delivered"})
    assert api("sofia").get(path).json()["paid_paise"] == order["total_paise"]
    assert api("priya").post(f"{path}/refunds", {"amount_paise": 100, "reason": "late"}).status_code == 201
