"""Sharding: one table in many databases. With real SQLite files, so you can open them and look.

Three decisions: which column decides (the shard key), how an order number tells its database, and how to add databases while the shop is open.
"""
from __future__ import annotations

import argparse
import heapq
import random
import sqlite3
import tempfile
import threading
import time
from collections import Counter
from pathlib import Path

from .ring import number
from .show import table

BUCKETS = 64  # many small buckets, few databases. Later we move whole buckets, and no order ever changes its bucket.


def bucket_of(customer_id: int) -> int:
    return number(f"customer-{customer_id}") % BUCKETS


class OrderNumbers:
    """An order number that no database has to hand out: 41 bits time, 10 bits bucket, 12 bits counter.

    Newer orders have larger numbers (only inside the same millisecond the bucket decides). The bucket stands inside, so an order
    number alone is enough to find its database. Careful: such numbers are too large for JavaScript, so an API must send them as text.
    """

    def __init__(self) -> None:
        self.lock, self.last, self.count = threading.Lock(), 0, 0

    def new(self, bucket: int) -> int:
        with self.lock:
            now = max(self.last, int(time.time() * 1000) - 1_700_000_000_000)
            self.count = self.count + 1 if now == self.last else 0
            if self.count >= 4096:
                now, self.count = now + 1, 0
            self.last = now
            return now << 22 | bucket << 12 | self.count

    @staticmethod
    def bucket(order_id: int) -> int:
        return order_id >> 12 & 1023


class Orders:
    def __init__(self, folder: Path, databases: int) -> None:
        self.folder, self.lock, self.numbers, self.dbs = folder, threading.RLock(), OrderNumbers(), []
        self.add_databases(databases)
        self.read = {b: b % databases for b in range(BUCKETS)}  # bucket -> the database we read from
        self.also = {}  # bucket -> a second database that gets every new order while the bucket is moving

    def add_databases(self, count: int) -> None:
        for _ in range(count):
            db = sqlite3.connect(self.folder / f"orders-{len(self.dbs) + 1}.db", check_same_thread=False, isolation_level=None)
            db.executescript("""PRAGMA synchronous = OFF;
                CREATE TABLE orders (id INTEGER PRIMARY KEY, bucket INTEGER, customer_id INTEGER, total_paise INTEGER);
                CREATE INDEX by_customer ON orders(customer_id); CREATE INDEX by_bucket ON orders(bucket);""")
            self.dbs.append(db)

    def place(self, customer_id: int, total_paise: int) -> int:
        bucket = bucket_of(customer_id)
        with self.lock:  # nobody may change the map between our look at it and our write
            row = (self.numbers.new(bucket), bucket, customer_id, total_paise)
            for i in {self.read[bucket], self.also.get(bucket, self.read[bucket])}:
                self.dbs[i].execute("INSERT INTO orders VALUES (?, ?, ?, ?)", row)
        return row[0]

    def _ask(self, i: int, sql: str, *values) -> list:
        with self.lock:
            return self.dbs[i].execute(sql, values).fetchall()

    def get(self, order_id: int) -> tuple | None:
        """One database, because the bucket stands in the number."""
        return next(iter(self._ask(self.read[OrderNumbers.bucket(order_id)], "SELECT * FROM orders WHERE id = ?", order_id)), None)

    def of_customer(self, customer_id: int) -> list:
        """One database, because the customer is the shard key."""
        return self._ask(self.read[bucket_of(customer_id)], "SELECT * FROM orders WHERE customer_id = ? ORDER BY id DESC", customer_id)

    def latest(self, n: int) -> list:
        """ALL databases. Each one gives its newest n orders, and we merge them. As slow as the slowest database."""
        lists = []
        for i in range(len(self.dbs)):
            mine = [b for b, where in self.read.items() if where == i]
            if mine:
                lists.append(self._ask(i, f"SELECT * FROM orders WHERE bucket IN ({','.join('?' * len(mine))}) ORDER BY id DESC LIMIT ?", *mine, n))
        return list(heapq.merge(*lists, key=lambda row: -row[0]))[:n]

    def move(self, bucket: int, to: int) -> int:
        """Move one bucket to another database while orders keep coming in. Every step can be stopped and started again."""
        old = self.read[bucket]
        with self.lock:
            self.also[bucket] = to  # 1. from now on, new orders are written to both
        copied, last = 0, 0
        while rows := self._ask(old, "SELECT * FROM orders WHERE bucket = ? AND id > ? ORDER BY id LIMIT 200", bucket, last):  # 2. copy the old ones, in small steps
            with self.lock:
                self.dbs[to].executemany("INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?)", rows)
            copied, last = copied + len(rows), rows[-1][0]
            time.sleep(0.002)  # let the customers through
        check = "SELECT COUNT(*), SUM(total_paise), SUM(id % 1000003) FROM orders WHERE bucket = ?"
        with self.lock:
            if self._ask(old, check, bucket) != self._ask(to, check, bucket):  # 3. compare before you trust it
                raise RuntimeError(f"bucket {bucket}: the copy is different, we keep the old one")
            self.read[bucket] = to  # 4. switch, in one moment
            del self.also[bucket]
            self.dbs[old].execute("DELETE FROM orders WHERE bucket = ?", (bucket,))  # 5. in real life: a week later
        return copied


def shard_keys(orders: int = 30_000, databases: int = 4, seed: int = 9) -> list[list[str]]:
    """How even is the work, for one busy day? A real day at Meridian: Bengaluru ships nearly half of everything."""
    rng = random.Random(seed)
    rows = [(rng.choices(["BLR", "BHI", "GGN"], [45, 35, 20])[0], "2026-11-27", int(rng.paretovariate(1.2) * 50) % 40_000) for _ in range(orders)]
    out = []
    for name, where in (("day of the order", lambda r: number(r[1])), ("warehouse", lambda r: ["BLR", "BHI", "GGN"].index(r[0])), ("customer", lambda r: number(f"customer-{r[2]}"))):
        count = Counter(where(r) % databases for r in rows)
        out.append([name, f"{max(count.values()) / orders:.0%}", f"{len(count)} of {databases}"])
    return out


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="scale shards", description=__doc__)
    p.add_argument("--keep", metavar="FOLDER", help="keep the database files here, so that you can look at them")
    a = p.parse_args(argv)
    print("Which column should decide? 30,000 orders of one day, 4 databases. (Perfect would be 25% on each.)\n")
    print(table(["shard key", "work of the busiest database", "databases that work today"], shard_keys()))
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(a.keep or temporary)
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("orders-*.db"):
            old.unlink()
        shop, rng = Orders(folder, 4), random.Random(4)
        placed = [shop.place(rng.randint(1, 5000), rng.randint(10_000, 900_000)) for _ in range(20_000)]
        print("\n20,000 orders in 4 databases:", ", ".join(f"{shop._ask(i, 'SELECT COUNT(*) FROM orders')[0][0]:,}" for i in range(4)))
        number_, customer = placed[-1], shop.get(placed[-1])[2]
        print(f"Order {number_} is in bucket {OrderNumbers.bucket(number_)}, so in database {shop.read[OrderNumbers.bucket(number_)] + 1}. No search needed.")
        print(f"Customer {customer} has {len(shop.of_customer(customer))} orders, all in the same database.")

        print("\nNow 4 more databases, while the shop is open:")
        stop, during = threading.Event(), []

        def shoppers() -> None:
            while not stop.is_set():
                during.append(shop.place(rng.randint(1, 5000), 50_000))
                time.sleep(0.0005)
        crowd = threading.Thread(target=shoppers)
        crowd.start()
        shop.add_databases(4)
        copied = sum(shop.move(bucket, 4 + bucket % 4) for bucket in range(BUCKETS // 2, BUCKETS))
        stop.set()
        crowd.join()
        everything = placed + during
        found = [shop.get(i) for i in everything]
        rows = [shop._ask(i, "SELECT COUNT(*) FROM orders")[0][0] for i in range(8)]
        print(f"  moved 32 of 64 buckets, copied {copied:,} orders, and {len(during):,} new orders came in meanwhile")
        print(f"  {'PASS' if all(found) else 'FAIL'}  every order can still be found")
        print(f"  {'PASS' if sum(rows) == len(everything) else 'FAIL'}  no order exists twice")
        print(f"  {'PASS' if [r[0] for r in shop.latest(50)] == sorted(everything, reverse=True)[:50] else 'FAIL'}  the newest 50 orders are right, merged from 8 databases")
        print("  orders per database:", ", ".join(f"{n:,}" for n in rows))
        for db in shop.dbs:
            db.close()


if __name__ == "__main__":
    main()
