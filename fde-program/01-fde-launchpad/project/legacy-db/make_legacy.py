"""Build Meridian's legacy database.

    python make_legacy.py                     # SQLite file: ../build/meridian_legacy.db (no Docker needed)
    python make_legacy.py --csv               # also write CSV files for the real SQL Server container

The clean data from meridian_data.py is made dirty here, on purpose, in the ways real
20-year-old databases are dirty. Each kind of dirt is counted in ../build/legacy_truth.json,
so in Module 2 you can prove your pipeline found all of it.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sqlite3
from datetime import datetime
from pathlib import Path

from meridian_data import SEED, generate

BUILD = Path(__file__).resolve().parent.parent / "build"

# Nobody planned these codes. Three ERP upgrades each added their own.
LEGACY_STATUS = {
    "placed": ["N", "NEW", "New "], "paid": ["P", "PAID"], "picking": ["PICK", "PK"], "packed": ["PKD", "PACKED"],
    "shipped": ["S", "SHP", "Shipped"], "delivered": ["D", "DLV", "DELIVERED"],
    "cancelled": ["C", "CXL", "CANCELLED"], "returned": ["R", "RTN"],
}

SCHEMA = """
CREATE TABLE CUST_MST (CUST_ID INTEGER, CUST_NM TEXT, EMAIL_ID TEXT, PHONE_NO TEXT, DOB TEXT, CITY TEXT,
                       PIN_CD TEXT, CRT_DT TEXT, STAT_FLG TEXT, ROW_VER INTEGER);
CREATE TABLE PROD_MST (PROD_CD TEXT, PROD_DESC TEXT, CAT_CD TEXT, UNIT_PRC TEXT, ACTV_FLG TEXT, ROW_VER INTEGER);
CREATE TABLE WH_MST   (WH_CD TEXT, WH_NM TEXT, CITY TEXT);
CREATE TABLE ORD_HDR  (ORD_NO INTEGER, CUST_ID INTEGER, ORD_DT TEXT, ORD_STAT TEXT, PAY_MODE TEXT, TOT_AMT TEXT,
                       WH_CD TEXT, LST_UPD_DT TEXT, ROW_VER INTEGER);
CREATE TABLE ORD_DTL  (ORD_NO INTEGER, LINE_NO INTEGER, PROD_CD TEXT, QTY INTEGER, UNIT_PRC TEXT, DISC_PCT INTEGER);
CREATE TABLE INV_STK  (WH_CD TEXT, PROD_CD TEXT, QTY_ON_HAND INTEGER, QTY_RSVD INTEGER, LST_UPD_DT TEXT,
                       ROW_VER INTEGER);
CREATE INDEX IX_ORD_HDR_RV ON ORD_HDR (ROW_VER);
CREATE INDEX IX_ORD_DTL_NO ON ORD_DTL (ORD_NO);
CREATE INDEX IX_INV_STK_RV ON INV_STK (ROW_VER);

-- The same views the real SQL Server exposes in schema fde (see secure-access/01_least_privilege.sql).
CREATE VIEW v_customer AS SELECT CUST_ID, CITY, SUBSTR(PIN_CD, 1, 3) AS PIN_AREA, STAT_FLG, ROW_VER,
    SUBSTR(LOWER(TRIM(EMAIL_ID)), 1, 1) || '***@' ||
    SUBSTR(LOWER(TRIM(EMAIL_ID)), INSTR(TRIM(EMAIL_ID), '@') + 1) AS EMAIL_MASKED FROM CUST_MST;
CREATE VIEW v_product    AS SELECT * FROM PROD_MST;
CREATE VIEW v_order      AS SELECT * FROM ORD_HDR;
CREATE VIEW v_order_line AS SELECT * FROM ORD_DTL;
CREATE VIEW v_stock      AS SELECT * FROM INV_STK;
"""


def messy_date(rng: random.Random, value: datetime) -> str:
    """The same moment written the four ways Meridian's systems write it. Day comes first, as in India."""
    return rng.choices([
        value.strftime("%Y-%m-%d %H:%M:%S"),
        value.strftime("%d/%m/%Y %H:%M"),
        value.strftime("%d-%b-%Y %H:%M").upper(),
        value.strftime("%Y%m%d%H%M%S"),
    ], [60, 22, 12, 6])[0]


def messy_money(rng: random.Random, paise: int) -> str:
    rupees = paise / 100
    return rng.choices([f"{rupees:.2f}", f"Rs. {rupees:,.2f}", f"₹{rupees:,.2f}", f" {rupees:.2f} "], [70, 14, 8, 8])[0]


def build(db_path: Path, scale: int = 1) -> dict:
    data = generate(customers=2000, products=300, orders=12000 * scale)
    rng = random.Random(SEED + 1)
    sku = {p["product_id"]: p["sku"] for p in data.products}
    wh = {w["warehouse_id"]: w["code"] for w in data.warehouses}
    truth = {k: 0 for k in ("bad_date", "bad_quantity", "unknown_product", "orphan_customer",
                            "total_mismatch", "duplicate_customer", "missing_email")}
    truth["bad_orders"] = []

    cust, prod, hdr, dtl, inv = [], [], [], [], []
    row_ver = 1000  # like SQL Server's rowversion: a number that only ever goes up

    for c in data.customers:
        row_ver += 1
        email = c["email"]
        if rng.random() < 0.02:
            email, truth["missing_email"] = None, truth["missing_email"] + 1
        elif rng.random() < 0.15:
            email = f" {email.upper()} "
        name = c["full_name"].upper() if rng.random() < 0.3 else c["full_name"] + ("  " if rng.random() < 0.2 else "")
        row = (c["customer_id"], name, email, c["phone"].replace("+91", rng.choice(["+91", "0", "91-", ""])),
               c["date_of_birth"], c["city"], c["pincode"], messy_date(rng, c["created_at"]),
               "Y" if c["status"] == "active" else "N", row_ver)
        cust.append(row)
        if rng.random() < 0.01:  # the same row saved twice by a double-click in 2009
            row_ver += 1
            cust.append(row[:-1] + (row_ver,))
            truth["duplicate_customer"] += 1

    for p in data.products:
        row_ver += 1
        prod.append((p["sku"], p["name"], p["category"].upper()[:4], messy_money(rng, p["unit_price_paise"]),
                     "Y" if p["is_active"] else "N", row_ver))

    lines_by_order: dict[int, list[dict]] = {}
    for item in data.order_items:
        lines_by_order.setdefault(item["order_id"], []).append(item)

    for o in sorted(data.orders, key=lambda r: r["updated_at"]):
        row_ver += 1
        problems = []
        ordered_text, customer, total = messy_date(rng, o["ordered_at"]), o["customer_id"], o["total_paise"]
        if rng.random() < 0.002:
            ordered_text = rng.choice(["00/00/0000", "", "31/02/2026 10:00"])
            problems.append("bad_date")
        if rng.random() < 0.004:
            customer = 900000 + rng.randint(1, 999)
            problems.append("orphan_customer")
        if rng.random() < 0.008:
            total += rng.choice([-10000, 5000, 100])
            problems.append("total_mismatch")
        lines = lines_by_order[o["order_id"]]
        spoil = rng.random()
        for index, item in enumerate(lines):
            qty, code = item["quantity"], sku[item["product_id"]]
            if index == 0 and spoil < 0.003:
                qty = rng.choice([0, -1, -2])
                problems.append("bad_quantity")
            elif index == 0 and spoil < 0.006:
                code = "MR-OLD-9999"
                problems.append("unknown_product")
            dtl.append((o["order_id"], item["line_no"], code, qty,
                        messy_money(rng, item["unit_price_paise"]), item["discount_pct"]))
        hdr.append((o["order_id"], customer, ordered_text, rng.choice(LEGACY_STATUS[o["status"]]),
                    o["payment_method"].upper(), messy_money(rng, total), wh[o["warehouse_id"]],
                    messy_date(rng, o["updated_at"]), row_ver))
        for problem in problems:
            truth[problem] += 1
        if problems:
            truth["bad_orders"].append({"order_id": o["order_id"], "problems": sorted(problems)})

    for s in data.inventory:
        row_ver += 1
        inv.append((wh[s["warehouse_id"]], sku[s["product_id"]], s["on_hand"], s["reserved"],
                    messy_date(rng, s["updated_at"]), row_ver))

    db_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.unlink(missing_ok=True)
    tables = {"CUST_MST": cust, "PROD_MST": prod, "ORD_HDR": hdr, "ORD_DTL": dtl, "INV_STK": inv,
              "WH_MST": [(w["code"], w["name"], w["city"]) for w in data.warehouses]}
    with sqlite3.connect(db_path) as con:
        con.executescript(SCHEMA)
        for table, rows in tables.items():
            con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(rows[0]))})", rows)
    con.close()

    truth["rows"] = {name: len(rows) for name, rows in tables.items()}
    truth["max_row_ver"] = row_ver
    (db_path.parent / "legacy_truth.json").write_text(json.dumps(truth, indent=2))
    return {"truth": truth, "tables": tables}


def write_csv(tables: dict[str, list[tuple]], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with open(folder / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--csv", action="store_true", help="also write CSV files for the SQL Server container")
    parser.add_argument("--scale", type=int, default=1, help="multiply the number of orders (try 10 in Module 2)")
    args = parser.parse_args()

    result = build(BUILD / "meridian_legacy.db", args.scale)
    if args.csv:
        write_csv(result["tables"], BUILD / "legacy_csv")
    print(f"Built {BUILD / 'meridian_legacy.db'}")
    for name, count in result["truth"]["rows"].items():
        print(f"  {name:<9} {count:>7,} rows")
    print(f"  dirty orders planted: {len(result['truth']['bad_orders'])}")
