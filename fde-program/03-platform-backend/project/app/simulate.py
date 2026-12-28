"""Makes the platform look alive: customers order and pay, the warehouse picks, packs and ships.

    python -m app.simulate                    # one new order about every second, until you press Ctrl+C
    python -m app.simulate --rate 5 --seconds 30
"""
from __future__ import annotations

import argparse
import random
import time

from .client import Meridian
from .config import Settings
from .gateway import pay, settle_refunds

NEXT = {"paid": "picking", "picking": "packed", "packed": "shipped", "shipped": "delivered"}


def one_step(shop: Meridian, warehouse: Meridian, secret: str, stock: list[dict], rng: random.Random) -> str:
    """One random thing that happens in a normal day."""
    roll = rng.random()
    if roll < 0.45:
        items = rng.sample(stock, rng.choice([1, 1, 2, 3]))
        order = shop.post("/orders", {"customer_id": rng.randint(1, 50), "payment_method": rng.choice(["upi", "upi", "card", "cod"]),
                                      "lines": [{"sku": sku, "quantity": rng.randint(1, 2)} for sku in {i["sku"] for i in items}]})
        if order["payment_method"] != "cod" and rng.random() < 0.9:
            pay(shop, secret, order["id"], fail=rng.random() < 0.1)
        return f"order {order['id']} placed in {order['city']}"
    if roll < 0.95:
        status = rng.choices(list(NEXT), [4, 3, 3, 2])[0]
        page = warehouse.get("/orders", status=status, limit=20)["items"]
        if not page:
            return "warehouse is waiting for work"
        order = rng.choice(page)
        warehouse.post(f"/orders/{order['id']}/status", {"to": NEXT[status], "expected_version": order["version"]})
        return f"order {order['id']} {NEXT[status]}"
    page = shop.get("/orders", status=rng.choice(["placed", "paid"]), limit=20)["items"]
    if not page:
        return "nobody cancels today"
    order = rng.choice(page)
    shop.post(f"/orders/{order['id']}/status", {"to": "cancelled", "note": "Customer changed their mind"})
    settle_refunds(shop, secret, order["id"])
    return f"order {order['id']} cancelled"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rate", type=float, default=2, help="things that happen per second")
    parser.add_argument("--seconds", type=float, default=0, help="0 = until Ctrl+C")
    args = parser.parse_args()
    shop, warehouse, secret = Meridian("priya"), Meridian("arjun"), Settings().webhook_secret.get_secret_value()
    stock = [row for row in shop.get("/stock", limit=500) if row["available"] > 30 and row["for_sale"]]
    rng, started, count = random.Random(), time.monotonic(), 0
    try:
        while not args.seconds or time.monotonic() - started < args.seconds:
            try:
                print(one_step(shop, warehouse, secret, stock, rng), flush=True)
            except RuntimeError as err:  # out of stock, someone else moved it first: normal life in a shop
                print(f"  refused: {err}", flush=True)
            count += 1
            time.sleep(rng.expovariate(args.rate))
    except KeyboardInterrupt:
        pass
    print(f"{count} things happened.")


if __name__ == "__main__":
    main()
