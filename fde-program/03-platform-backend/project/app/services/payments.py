"""Payments. We never see a card number: the gateway does that part and tells us the result in a signed message."""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import time

from sqlalchemy import select

from ..errors import Problem
from ..events import emit
from ..models import HandledEvent, Order, Payment, Refund
from . import orders

TOLERANCE_SECONDS = 300


def start(session, order: Order) -> Payment:
    """Ask the gateway to collect money. Asking twice gives the same open payment back, not a second charge."""
    if order.payment_method == "cod":
        raise Problem(409, "cash_on_delivery", "This order is paid in cash at the door.")
    if order.status != "placed":
        raise Problem(409, "not_payable", f"An order that is {order.status!r} cannot be paid.")
    waiting = session.scalar(select(Payment).where(Payment.order_id == order.id, Payment.status == "created"))
    if waiting:
        return waiting
    payment = Payment(order_id=order.id, gateway_ref=f"pay_{secrets.token_hex(8)}", amount_paise=order.total_paise)
    session.add(payment)
    session.flush()
    return payment


def sign(secret: str, body: bytes, timestamp: int) -> str:
    mac = hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={mac}"


def check_signature(secret: str, body: bytes, header: str | None, now: float | None = None) -> None:
    """Is this message really from the gateway, unchanged, and recent?"""
    try:
        parts = dict(part.split("=", 1) for part in (header or "").split(","))
        timestamp, given = int(parts["t"]), parts["v1"]
    except (KeyError, ValueError):
        raise Problem(400, "signature_missing", "The signature header is missing or unreadable.") from None
    expected = sign(secret, body, timestamp).split("v1=")[1]
    if not hmac.compare_digest(expected, given):  # normal == stops at the first wrong character and leaks how close you were
        raise Problem(400, "signature_wrong", "The signature does not match the message.")
    if abs((now or time.time()) - timestamp) > TOLERANCE_SECONDS:  # stops someone replaying a message they recorded last week
        raise Problem(400, "signature_too_old", "The message is too old.")


def handle_webhook(session, body: bytes) -> str:
    """Apply one gateway message. Gateways repeat messages until we answer 200, so repeats must do nothing."""
    try:
        message = json.loads(body)
        event_id, kind, reference, amount = message["event_id"], message["type"], message["reference"], message["amount_paise"]
    except (ValueError, KeyError, TypeError):
        raise Problem(422, "webhook_unreadable", "Expected event_id, type, reference and amount_paise.") from None
    if session.get(HandledEvent, ("gateway", event_id)):
        return "duplicate"
    session.add(HandledEvent(consumer="gateway", event_id=event_id))
    session.flush()

    if kind in ("payment.captured", "payment.failed"):
        return _payment_result(session, kind, reference, amount)
    if kind == "refund.processed":
        return _refund_result(session, int(reference), amount)
    return "ignored"  # new message types will appear one day; they are not an error


def _payment_result(session, kind: str, reference: str, amount: int) -> str:
    payment = session.scalar(select(Payment).where(Payment.gateway_ref == reference).with_for_update())
    if payment is None:
        raise Problem(404, "payment_not_found", f"Unknown payment {reference}.")
    order = orders.get(session, payment.order_id, lock=True)
    if payment.status != "created":
        return "already settled"
    if kind == "payment.failed":
        payment.status = "failed"
        emit(session, "payment.failed", "gateway", order.id, reference=reference)
        return "recorded"
    if amount != payment.amount_paise:
        raise Problem(409, "amount_mismatch", f"Expected {payment.amount_paise} paise, the gateway says {amount}.")
    payment.status = "captured"
    session.flush()
    if order.status == "placed":
        orders.apply_move(session, "gateway", order, "paid")
        return "paid"
    # The customer paid at the very moment support cancelled the order. Keep the record, and give the money back.
    emit(session, "payment.after_cancel", "gateway", order.id, reference=reference, amount_paise=amount)
    orders.request_refund(session, "system", order, amount, "Payment arrived after the order was cancelled", approved_by=None)
    return "refunding"


def _refund_result(session, refund_id: int, amount: int) -> str:
    refund = session.get(Refund, refund_id, with_for_update=True)
    if refund is None:
        raise Problem(404, "refund_not_found", f"Unknown refund {refund_id}.")
    if refund.status != "pending":
        return "already settled"
    if amount != refund.amount_paise:
        raise Problem(409, "amount_mismatch", f"Expected {refund.amount_paise} paise, the gateway says {amount}.")
    refund.status = "processed"
    emit(session, "refund.processed", "gateway", refund.order_id, refund_id=refund.id, amount_paise=amount)
    return "refunded"
