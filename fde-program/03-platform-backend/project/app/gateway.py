"""A pretend payment gateway, so you can practise with money without using any.

    python -m app.gateway pay 106001             # the customer pays: sends a signed "payment.captured" message
    python -m app.gateway pay 106001 --twice     # the same message again, as real gateways do
    python -m app.gateway pay 106001 --tamper    # somebody changes the amount on the way
    python -m app.gateway pay 106001 --late      # somebody replays an old message
    python -m app.gateway pay 106001 --fail      # the bank says no
    python -m app.gateway refund 106001          # settle the pending refunds of an order
"""
from __future__ import annotations

import argparse
import json
import time
import uuid

from .client import Meridian
from .config import Settings
from .services.payments import sign


def send(client: Meridian, secret: str, kind: str, reference: str, amount: int, *, event_id: str | None = None,
         tamper: bool = False, late: bool = False) -> tuple[int, dict]:
    body = json.dumps({"event_id": event_id or f"evt_{uuid.uuid4().hex}", "type": kind, "reference": reference, "amount_paise": amount}).encode()
    signature = sign(secret, body, int(time.time()) - (3600 if late else 0))
    if tamper:
        body = body.replace(str(amount).encode(), b"1")
    answer = client.http.post("/api/payments/webhook", content=body,
                              headers={"X-Meridian-Signature": signature, "Content-Type": "application/json"})
    return answer.status_code, answer.json()


def pay(client: Meridian, secret: str, order_id: int, fail: bool = False, twice: bool = False, **tricks) -> list[tuple[int, dict]]:
    payment = client.post(f"/orders/{order_id}/payments")
    kind, event_id = ("payment.failed" if fail else "payment.captured"), f"evt_{uuid.uuid4().hex}"
    return [send(client, secret, kind, payment["gateway_ref"], payment["amount_paise"], event_id=event_id, **tricks)
            for _ in range(2 if twice else 1)]


def settle_refunds(client: Meridian, secret: str, order_id: int) -> list[tuple[int, dict]]:
    refunds = [r for r in client.get(f"/orders/{order_id}")["refunds"] if r["status"] == "pending"]
    return [send(client, secret, "refund.processed", str(r["id"]), r["amount_paise"]) for r in refunds]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["pay", "refund"])
    parser.add_argument("order_id", type=int)
    for flag in ("--fail", "--twice", "--tamper", "--late"):
        parser.add_argument(flag, action="store_true")
    args = parser.parse_args()
    client, secret = Meridian("priya"), Settings().webhook_secret.get_secret_value()
    try:
        if args.action == "pay":
            answers = pay(client, secret, args.order_id, fail=args.fail, twice=args.twice, tamper=args.tamper, late=args.late)
        else:
            answers = settle_refunds(client, secret, args.order_id) or [(0, {"result": "no pending refunds"})]
    except RuntimeError as err:
        raise SystemExit(f"The platform said no: {err}") from None
    for status, body in answers:
        print(status, json.dumps(body))
    print("order is now:", client.get(f"/orders/{args.order_id}")["status"])


if __name__ == "__main__":
    main()
