"""Write clean records to the platform's landing database (SQLite or PostgreSQL, same SQL).

Three ideas make a re-run safe:
  1. UPSERT: insert, or update if the key exists. Loading a record twice equals loading it once.
  2. Only newer wins: an update applies only if its row_ver is higher than the one we already have.
  3. Data and bookmark are saved in ONE transaction. A crash can never save one without the other.
"""
from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterable
from contextlib import contextmanager
from datetime import datetime, timezone

from sqlalchemy import create_engine, event, text

TABLES = """
CREATE TABLE IF NOT EXISTS customers (customer_id INTEGER PRIMARY KEY, city TEXT NOT NULL, pin_area TEXT NOT NULL,
    email_masked TEXT, is_active BOOLEAN NOT NULL, row_ver BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS products (sku TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
    unit_price_paise INTEGER NOT NULL, is_active BOOLEAN NOT NULL, row_ver BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS stock (warehouse TEXT NOT NULL, sku TEXT NOT NULL, on_hand INTEGER NOT NULL,
    reserved INTEGER NOT NULL, row_ver BIGINT NOT NULL, PRIMARY KEY (warehouse, sku));
CREATE TABLE IF NOT EXISTS orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, ordered_at TIMESTAMP NOT NULL,
    status TEXT NOT NULL, payment_method TEXT NOT NULL, total_paise INTEGER NOT NULL, warehouse TEXT NOT NULL,
    updated_at TIMESTAMP NOT NULL, row_ver BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS order_lines (order_id INTEGER NOT NULL, line_no INTEGER NOT NULL, sku TEXT NOT NULL,
    quantity INTEGER NOT NULL, unit_price_paise INTEGER NOT NULL, discount_pct INTEGER NOT NULL,
    PRIMARY KEY (order_id, line_no));
CREATE TABLE IF NOT EXISTS quarantine (entity TEXT NOT NULL, source_key TEXT NOT NULL, reasons TEXT NOT NULL,
    payload TEXT NOT NULL, run_id TEXT NOT NULL, PRIMARY KEY (entity, source_key));
CREATE TABLE IF NOT EXISTS checkpoints (entity TEXT PRIMARY KEY, last_row_ver BIGINT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, started_at TEXT NOT NULL, finished_at TEXT, status TEXT NOT NULL,
    records_read INTEGER, records_loaded INTEGER, records_quarantined INTEGER, note TEXT);
"""
# SQLite has no date type. Say how to store one, instead of relying on a default that Python is retiring.
sqlite3.register_adapter(datetime, lambda moment: moment.isoformat(" "))

KEYS = {"customers": ["customer_id"], "products": ["sku"], "stock": ["warehouse", "sku"], "orders": ["order_id"]}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Target:
    def __init__(self, url: str):
        self.engine = create_engine(url)
        if url.startswith("sqlite"):
            event.listen(self.engine, "connect", lambda con, _: con.execute("PRAGMA journal_mode = WAL"))
        with self.engine.begin() as con:
            for statement in TABLES.split(";"):
                if statement.strip():
                    con.execute(text(statement))

    @contextmanager
    def transaction(self):
        """Everything inside happens, or nothing does."""
        with self.engine.begin() as con:
            yield con

    def checkpoint(self, entity: str) -> int:
        with self.engine.connect() as con:
            return con.execute(text("SELECT last_row_ver FROM checkpoints WHERE entity = :e"), {"e": entity}).scalar() or 0

    @staticmethod
    def save_checkpoint(con, entity: str, row_ver: int) -> None:
        con.execute(text("INSERT INTO checkpoints VALUES (:e, :v, :t) ON CONFLICT (entity) DO UPDATE "
                         "SET last_row_ver = excluded.last_row_ver, updated_at = excluded.updated_at"),
                    {"e": entity, "v": row_ver, "t": now()})

    @staticmethod
    def upsert(con, entity: str, rows: list[dict]) -> None:
        if not rows:
            return
        keys, columns = KEYS[entity], list(rows[0])
        updates = ", ".join(f"{c} = excluded.{c}" for c in columns if c not in keys)
        con.execute(text(f"INSERT INTO {entity} ({', '.join(columns)}) VALUES ({', '.join(':' + c for c in columns)}) "
                         f"ON CONFLICT ({', '.join(keys)}) DO UPDATE SET {updates} "
                         f"WHERE excluded.row_ver >= {entity}.row_ver"), rows)

    @staticmethod
    def replace_lines(con, orders: Iterable) -> None:
        """An order's lines are replaced as a set, so a line removed in the legacy system disappears here too."""
        ids, lines = [], []
        for order in orders:
            ids.append({"id": order.order_id})
            lines += [{"order_id": order.order_id, **line.model_dump()} for line in order.lines]
        if ids:
            con.execute(text("DELETE FROM order_lines WHERE order_id = :id"), ids)
            con.execute(text("INSERT INTO order_lines (order_id, line_no, sku, quantity, unit_price_paise, discount_pct) "
                             "VALUES (:order_id, :line_no, :sku, :quantity, :unit_price_paise, :discount_pct)"), lines)

    @staticmethod
    def quarantine(con, entity: str, run_id: str, rejected: list[tuple[str, list[str], dict]], accepted: list[str]) -> None:
        for key, reasons, payload in rejected:
            con.execute(text("INSERT INTO quarantine VALUES (:e, :k, :r, :p, :run) ON CONFLICT (entity, source_key) DO UPDATE "
                             "SET reasons = excluded.reasons, payload = excluded.payload, run_id = excluded.run_id"),
                        {"e": entity, "k": key, "r": json.dumps(reasons, ensure_ascii=False),
                         "p": json.dumps(payload, default=str, ensure_ascii=False), "run": run_id})
        if accepted:  # a record fixed in the legacy system leaves quarantine by itself
            con.execute(text("DELETE FROM quarantine WHERE entity = :e AND source_key = :k"),
                        [{"e": entity, "k": key} for key in accepted])

    @staticmethod
    def parked(con, entity: str) -> list[tuple[str, dict]]:
        rows = con.execute(text("SELECT source_key, payload FROM quarantine WHERE entity = :e ORDER BY source_key"), {"e": entity})
        return [(key, json.loads(payload)) for key, payload in rows]

    def known(self, table: str, column: str) -> set:
        with self.engine.connect() as con:
            return set(con.execute(text(f"SELECT {column} FROM {table}")).scalars())

    def start_run(self, run_id: str) -> None:
        with self.transaction() as con:
            con.execute(text("INSERT INTO runs (run_id, started_at, status) VALUES (:r, :t, 'running')"), {"r": run_id, "t": now()})

    def finish_run(self, run_id: str, status: str, counts: dict[str, int], note: str = "") -> None:
        with self.transaction() as con:
            con.execute(text("UPDATE runs SET finished_at = :t, status = :s, records_read = :read, records_loaded = :loaded, "
                             "records_quarantined = :quarantined, note = :n WHERE run_id = :r"),
                        {"t": now(), "s": status, "n": note, "r": run_id, **counts})
