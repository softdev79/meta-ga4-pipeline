"""Meridian's refund rules as plain code. The language model never decides an amount: it can only name a reason.

The numbers come from the policies in Module 5 (05-production-rag/project/policies). If a policy changes, change it here too:
tests/test_refund_rules.py names the clause for every rule.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

Kind = Literal["late_delivery", "damaged", "wrong_item", "lost", "returned", "cancelled"]
RANK = {"support": 1, "manager": 2, "finance": 3}

RUPEE = 100  # one rupee has 100 paise
LATE_SHARE, LATE_MOST, LATE_DAYS, LATE_ASK_WITHIN = 10, 500 * RUPEE, 2, 7
REPORT_WITHIN_DAYS, NO_PHOTO_BELOW = 2, 500 * RUPEE
LOST_AFTER_DAYS = 7
SUPPORT_MOST, MANAGER_MOST = 2_000 * RUPEE, 25_000 * RUPEE
MANY_REFUNDS = 3


def money(paise: int) -> str:
    whole, rest = divmod(paise, 100)
    text = str(whole)
    if len(text) > 3:  # the Indian way: 12,34,567
        head, tail = text[:-3], text[-3:]
        groups = [head[max(i - 2, 0):i] for i in range(len(head), 0, -2)][::-1]
        text = ",".join([*groups, tail])
    return f"₹{text}.{rest:02d}" if rest else f"₹{text}"


def day(d: date) -> str:
    return f"{d.day} {d:%b}"


@dataclass(frozen=True)
class Facts:
    """Everything the rules need. It comes from our own systems, never from what somebody typed."""
    order: dict
    promised_on: date | None
    delivered_on: date | None
    last_moved_on: date | None
    parcel: str
    refunds_90_days: int | None  # None: the CRM did not answer
    today: date


@dataclass(frozen=True)
class Decision:
    allowed: bool
    because: str
    policy: str
    amount_paise: int = 0
    approver: str = ""  # the lowest role that may approve
    evidence: tuple[str, ...] = ()
    question: str = ""  # something only the customer or the support agent can tell us


def decide(kind: Kind, facts: Facts, sku: str | None = None, has_photo: bool | None = None) -> Decision:
    order = facts.order
    refunded = sum(r["amount_paise"] for r in order["refunds"] if r["status"] != "failed")
    left = order["paid_paise"] - refunded
    seen = [f"Order {order['id']} is {order['status']}. The customer paid {money(order['paid_paise'])} ({order['payment_method']})."]
    if refunded:
        seen.append(f"{money(refunded)} was already refunded.")
    no = lambda because, policy, question="": Decision(False, because, policy, evidence=tuple(seen), question=question)
    if left <= 0:
        return no("There is no money left to refund on this order.", "Refunds policy 2.3")

    if kind == "late_delivery":
        if not (facts.promised_on and facts.delivered_on):
            return no("The parcel has not been delivered yet, so we cannot say how late it is.", "Refunds policy 3.1")
        late = (facts.delivered_on - facts.promised_on).days
        seen.append(f"Promised for {day(facts.promised_on)}, delivered on {day(facts.delivered_on)}: " + (f"{late} days late." if late > 0 else "on time."))
        if late < LATE_DAYS:
            return no(f"This refund needs a delay of at least {LATE_DAYS} days.", "Refunds policy 3.1")
        if (facts.today - facts.delivered_on).days > LATE_ASK_WITHIN:
            return no(f"The customer had to ask within {LATE_ASK_WITHIN} days after delivery.", "Refunds policy 3.2")
        if refunded:
            return no("This order already had a refund, and the late refund is paid only once.", "Refunds policy 3.3")
        amount, policy = min(order["total_paise"] * LATE_SHARE // 100, LATE_MOST), "Refunds policy 3.1"
        because = f"{LATE_SHARE}% of the order value, at most {money(LATE_MOST)}."
    elif kind in ("damaged", "wrong_item"):
        policy = "Damaged, wrong or missing items 2.1"
        if not facts.delivered_on:
            return no("The parcel has not been delivered yet.", "Damaged, wrong or missing items 1.1")
        lines = [line for line in order["lines"] if sku in (None, line["sku"])]
        if not lines:
            return no(f"{sku} is not part of this order.", policy)
        if len(lines) > 1:
            names = ", ".join(f"{line['name']} ({line['sku']})" for line in lines)
            return no("The order has more than one item.", policy, question=f"Which item is it: {names}?")
        amount = round(lines[0]["unit_price_paise"] * lines[0]["quantity"] * (100 - lines[0]["discount_pct"]) / 100)
        days = (facts.today - facts.delivered_on).days
        seen.append(f"Delivered on {day(facts.delivered_on)}, reported on {day(facts.today)}. Item: {lines[0]['name']}, {money(amount)}.")
        if days > REPORT_WITHIN_DAYS:
            return no("Damage has to be reported within 48 hours after delivery.", "Damaged, wrong or missing items 1.1")
        if amount >= NO_PHOTO_BELOW and not has_photo:
            return no("We need a photo for items of ₹500 or more.", "Damaged, wrong or missing items 1.1",
                      question="Did the customer send a photo?" if has_photo is None else "Please ask the customer for a photo first.")
        if has_photo:
            seen.append("The support agent says that there is a photo.")
        because = "Full price of the item, because the mistake was ours."
    elif kind == "lost":
        policy, amount, because = "Shipping and delivery 5.3", left, "The parcel counts as lost, so we pay back everything."
        quiet = (facts.today - facts.last_moved_on).days if facts.last_moved_on else 0
        seen.append(f"Courier status: {facts.parcel}." + (f" Last moved on {day(facts.last_moved_on)}, {quiet} days ago." if facts.last_moved_on else ""))
        if facts.delivered_on or (facts.parcel != "lost" and quiet < LOST_AFTER_DAYS):
            return no(f"A parcel counts as lost after {LOST_AFTER_DAYS} days without news.", policy)
    else:  # returned or cancelled
        policy = "Refunds policy 2.2" if kind == "returned" else "Cancelling an order 1.1"
        if order["status"] != kind:
            return no(f"The order is {order['status']}, not {kind}.", policy)
        amount, because = left, "The goods came back." if kind == "returned" else "The order was cancelled before it was shipped."

    amount = min(amount, left)
    total = refunded + amount
    approver = "support" if total <= SUPPORT_MOST else "manager" if total <= MANAGER_MOST else "finance"
    if facts.refunds_90_days is None:  # we cannot check the warning sign, so we take the careful way
        approver = max(approver, "manager", key=RANK.get)
        seen.append("Internal: the CRM did not answer, so a manager decides.")
    elif facts.refunds_90_days > MANY_REFUNDS:
        approver = max(approver, "manager", key=RANK.get)
        seen.append(f"Internal: {facts.refunds_90_days} refunds in 90 days, so a manager decides. Do not tell the customer (limits 2.1 and 2.2).")
    return Decision(True, because, policy, amount, approver, tuple(seen))
