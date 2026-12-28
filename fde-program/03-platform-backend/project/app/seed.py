"""Fill an empty database with Meridian's data.

    python -m app.seed                        # invented data from Module 1's generator
    python -m app.seed --landing landing.db   # the data your own Module 2 pipeline produced
    python -m app.seed --small                # 50 customers, 200 orders: fast, for tests and small servers
    python -m app.seed --if-empty             # do nothing when the database already has data (Module 10 starts it at every release)
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import func, insert, select

from .config import Settings
from .db import Database, utcnow
from .models import Customer, Order, OrderLine, Payment, Product, Stock, User
from .security import hash_password

DEMO_USERS = [("priya", "Priya Raman", "manager"), ("arjun", "Arjun Mehta", "ops"), ("sofia", "Sofia Khan", "support"),
              ("copilot", "Support Copilot (program)", "service")]


def from_generator(small: bool) -> dict[str, list[dict]]:
    folder = os.getenv("MERIDIAN_DATA_DIR") or Path(__file__).resolve().parents[3] / "01-fde-launchpad" / "project" / "legacy-db"
    sys.path.insert(0, str(folder))
    from meridian_data import END, generate
    data = generate(customers=50, products=40, orders=200) if small else generate(customers=2000, products=300, orders=6000)
    sku = {p["product_id"]: p["sku"] for p in data.products}
    code = {w["warehouse_id"]: w["code"] for w in data.warehouses}
    shift = utcnow().replace(tzinfo=None, microsecond=0) - END  # move the story to today, so "last 24 hours" is never empty
    return {
        "customers": [{"customer_id": c["customer_id"], "city": c["city"], "is_active": c["status"] == "active",
                       "email_masked": f"{c['email'][0]}***@{c['email'].split('@')[1]}"} for c in data.customers],
        "products": [{k: p[k] for k in ("sku", "name", "category", "unit_price_paise", "is_active")} for p in data.products],
        "stock": [{"warehouse": code[i["warehouse_id"]], "sku": sku[i["product_id"]], "on_hand": i["on_hand"], "reserved": i["reserved"]}
                  for i in data.inventory],
        "orders": [{"id": o["order_id"], "customer_id": o["customer_id"], "status": o["status"], "payment_method": o["payment_method"],
                    "total_paise": o["total_paise"], "warehouse": code[o["warehouse_id"]], "version": 1,
                    "created_at": (o["ordered_at"] + shift).replace(tzinfo=UTC), "updated_at": (o["updated_at"] + shift).replace(tzinfo=UTC)}
                   for o in data.orders],
        "lines": [{"order_id": i["order_id"], "line_no": i["line_no"], "sku": sku[i["product_id"]], "quantity": i["quantity"],
                   "unit_price_paise": i["unit_price_paise"], "discount_pct": i["discount_pct"]} for i in data.order_items],
    }


def from_landing(path: str) -> dict[str, list[dict]]:
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row

    def rows(sql):
        return [dict(r) for r in con.execute(sql)]
    newest = datetime.fromisoformat(con.execute("SELECT MAX(ordered_at) FROM orders").fetchone()[0])
    shift = utcnow().replace(tzinfo=None, microsecond=0) - newest
    orders = rows("SELECT order_id AS id, customer_id, status, payment_method, total_paise, warehouse, 1 AS version, "
                  "ordered_at AS created_at, updated_at FROM orders")
    for order in orders:
        for name in ("created_at", "updated_at"):
            order[name] = (datetime.fromisoformat(order[name]) + shift).replace(tzinfo=UTC)
    customers = rows("SELECT customer_id, city, email_masked, is_active FROM customers")
    products = rows("SELECT sku, name, category, unit_price_paise, is_active FROM products")
    for row in customers + products:
        row["is_active"] = bool(row["is_active"])
    return {"customers": customers, "products": products, "orders": orders,
            "stock": rows("SELECT warehouse, sku, on_hand, reserved FROM stock"),
            "lines": rows("SELECT order_id, line_no, sku, quantity, unit_price_paise, discount_pct FROM order_lines")}


def make_stock_agree(data: dict[str, list[dict]]) -> None:
    """Open orders must have their goods on the shelf and reserved. Old systems rarely agree with themselves; we start clean."""
    held: dict[tuple, int] = {}
    warehouse = {o["id"]: o["warehouse"] for o in data["orders"] if o["status"] in ("placed", "paid", "picking", "packed")}
    for line in data["lines"]:
        if line["order_id"] in warehouse:
            key = (warehouse[line["order_id"]], line["sku"])
            held[key] = held.get(key, 0) + line["quantity"]
    for row in data["stock"]:
        row["reserved"] = held.get((row["warehouse"], row["sku"]), 0)
        row["on_hand"] = max(row["on_hand"], row["reserved"])
        row["reorder_level"] = 20


def seed(db: Database, data: dict[str, list[dict]], password: str) -> dict[str, int]:
    make_stock_agree(data)
    for customer in data["customers"]:
        customer["is_active"] = customer["is_active"] or customer["customer_id"] <= 50  # the demo scripts order as customers 1-50
    paid = [o for o in data["orders"] if o["status"] in ("delivered", "returned")
            or (o["payment_method"] != "cod" and o["status"] not in ("placed", "cancelled"))]  # cash is paid at the door
    with db.begin() as s:
        if s.scalar(select(func.count()).select_from(User)):
            raise SystemExit("This database already has data. Delete the file (or use a new database) to start again.")
        s.execute(insert(User), [{"username": u, "full_name": n, "role": r, "password_hash": hash_password(password)} for u, n, r in DEMO_USERS])
        for model, name in ((Customer, "customers"), (Product, "products"), (Stock, "stock"), (Order, "orders"), (OrderLine, "lines")):
            s.execute(insert(model), data[name])
        s.execute(insert(Payment), [{"order_id": o["id"], "gateway_ref": f"pay_seed_{o['id']}", "amount_paise": o["total_paise"],
                                     "status": "captured", "created_at": o["created_at"]} for o in paid])
        if not db.is_sqlite:  # we chose the ids ourselves, so tell PostgreSQL where to continue counting
            for table in ("orders", "payments"):
                s.connection().exec_driver_sql(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), (SELECT MAX(id) FROM {table}))")
    return {name: len(rows) for name, rows in data.items()} | {"payments": len(paid), "users": len(DEMO_USERS)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--landing")
    parser.add_argument("--small", action="store_true")
    parser.add_argument("--if-empty", action="store_true")
    args = parser.parse_args()
    settings = Settings()
    password = os.getenv("MERIDIAN_DEMO_PASSWORD", "meridian-demo")
    if settings.env == "prod" and password == "meridian-demo":
        raise SystemExit("Set MERIDIAN_DEMO_PASSWORD to something private before seeding a server.")
    db = Database(settings.database_url)
    db.create_tables()
    with db.read() as s:
        if args.if_empty and s.scalar(select(func.count()).select_from(User)):
            return print("The database already has data. Nothing to do.")
    counts = seed(db, from_landing(args.landing) if args.landing else from_generator(args.small), password)
    for name, count in counts.items():
        print(f"  {name:<10} {count:>7,}")
    print("Log in as priya (manager), arjun (ops) or sofia (support)." + ("  Password: meridian-demo" if password == "meridian-demo" else ""))


if __name__ == "__main__":
    main()
