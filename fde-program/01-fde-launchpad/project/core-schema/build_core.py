"""Create the clean Meridian core database used by the SQL gym:  ../build/meridian_core.db"""
from __future__ import annotations

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "legacy-db"))
from meridian_data import generate  # noqa: E402

BUILD = HERE.parent / "build"
TABLES = ["customers", "products", "warehouses", "orders", "order_items", "inventory"]


def build(db_path: Path) -> dict[str, int]:
    data = generate()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.unlink(missing_ok=True)
    con = sqlite3.connect(db_path)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((HERE / "schema.sql").read_text())
    counts = {}
    for table in TABLES:
        rows = getattr(data, table)
        columns = list(rows[0])
        values = [tuple(v.isoformat(sep=" ") if isinstance(v, datetime) else v for v in r.values()) for r in rows]
        con.executemany(f"INSERT INTO {table} ({','.join(columns)}) VALUES ({','.join('?' * len(columns))})", values)
        counts[table] = len(rows)
    con.commit()
    con.close()
    return counts


if __name__ == "__main__":
    target = BUILD / "meridian_core.db"
    for name, count in build(target).items():
        print(f"  {name:<12} {count:>7,} rows")
    print(f"Built {target}")
