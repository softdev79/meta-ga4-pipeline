"""A database with a copy. What happens when the power goes out?   You need Docker and:  pip install "psycopg[binary]"

    python replica.py up [--distance 100]            start both servers. Distance in milliseconds: 1 = the next building, 100 = another continent
    python replica.py status                         who takes orders, who follows, how far behind?
    python replica.py drill [--distance 100] [--sync]   orders come in, the power goes out, the copy takes over
    python replica.py compare                        the drill three times: which setting loses what?
    python replica.py split                          the old server comes back and takes orders too. Find the difference and repair it
    python replica.py oops                           somebody deletes all orders, and the copy deletes them too. Get them back
    python replica.py down                           throw everything away

On AWS, RDS does all this for you (Multi-AZ, read replica, point in time recovery). After this lab you know what you are paying for.
"""
from __future__ import annotations

import argparse
import itertools
import os
import re
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

import psycopg

HERE = Path(__file__).resolve().parent
PORTS = {"db-a": 5441, "db-b": 5442, "restored": 5443}
LOGIN = "user=meridian password=lab-only dbname=meridian connect_timeout=1"
WHOEVER_TAKES_ORDERS = f"host=127.0.0.1,127.0.0.1 port=5441,5442 target_session_attrs=read-write {LOGIN}"      # the program knows both addresses, and takes the one that may write
CREATE = "create table if not exists orders (number bigint primary key, customer text not null, at timestamptz not null default now())"
CUSTOMERS, ENOUGH_MISSES = 8, 3


def compose(*words: str, env: dict | None = None) -> str:
    done = subprocess.run(["docker", "compose", *words], cwd=HERE, env=os.environ | (env or {}), capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"docker compose {' '.join(words)}:\n{done.stderr.strip()[-1500:]}")
    return done.stdout


def ask(server: str, sql: str, values: tuple = ()):
    with psycopg.connect(f"host=127.0.0.1 port={PORTS[server]} {LOGIN}", autocommit=True) as db:
        answer = db.execute(sql, values)
        return answer.fetchall() if answer.description else None


def numbers(server: str) -> set[int]:
    return {n for (n,) in ask(server, "select number from orders")}


def up(distance: float = 1, sync: bool = False) -> None:
    compose("--profile", "restore", "down", "-v", "--timeout", "1")
    compose("up", "-d", "--wait", env={"DISTANCE_MS": str(distance)})
    ask("db-a", CREATE)
    if sync:                                     # from now on, "your order is saved" means: saved on both
        ask("db-a", "alter system set synchronous_standby_names = '\"db-b\"'"), ask("db-a", "select pg_reload_conf()")
        while ask("db-a", "select sync_state from pg_stat_replication") != [("sync",)]:
            time.sleep(0.1)


def status() -> None:
    for server in ("db-a", "db-b"):
        try:
            (follows, orders), = ask(server, "select pg_is_in_recovery(), (select count(*) from orders)")
        except psycopg.OperationalError:
            print(f"{server}   does not answer")
            continue
        line = f"{server}   {'follows the other one, only reading' if follows else 'TAKES ORDERS'}   {orders:,} orders"
        for name, mode, late in ask(server, "select application_name, sync_state, coalesce(extract(milliseconds from replay_lag), 0)::int from pg_stat_replication"):
            line += f"   (followed by {name}, {late} ms behind, {'waits for it' if mode == 'sync' else 'does not wait for it'})"
        print(line)


class Shop:
    """Eight customers who order without a break. Each order has a number. If the answer does not come, the customer sends the SAME number again."""

    def __init__(self, first: int = 1):
        self.count, self.open, self.lock = itertools.count(first), True, threading.Lock()
        self.confirmed: list[tuple[int, float, str, float]] = []            # number, when, by which server, how long it took
        self.threads = [threading.Thread(target=self.customer, daemon=True) for _ in range(CUSTOMERS)]
        [t.start() for t in self.threads]

    def customer(self) -> None:
        db = None
        while self.open:
            number, start = next(self.count), time.monotonic()
            while self.open:
                try:
                    if db is None or db.closed:
                        db = psycopg.connect(WHOEVER_TAKES_ORDERS, autocommit=True)
                    db.execute("insert into orders (number, customer) values (%s, 'web') on conflict do nothing", (number,))
                    with self.lock:
                        self.confirmed.append((number, time.monotonic(), "db-a" if db.info.port == 5441 else "db-b", time.monotonic() - start))
                    break
                except psycopg.Error:
                    if db is not None:
                        db.close()
                    time.sleep(0.05)
            time.sleep(0.02)

    def close(self) -> None:
        self.open = False
        [t.join(5) for t in self.threads]


def power_cut(shop: Shop, say) -> dict:
    """Everything at the place of db-a is dark: the server and the line. What was still on the way is lost too.
    A guard looks every half second. After three misses it makes db-b the boss."""
    compose("kill", "-s", "SIGKILL", "distance", "db-a")
    cut, misses = time.monotonic(), 0
    say("  0.0 s  the place where db-a stands has no power, and its line is dead")
    while misses < ENOUGH_MISSES:                # not after one miss: a short hiccup must not start a move
        time.sleep(0.5)
        try:
            ask("db-a", "select 1")
            misses = 0
        except psycopg.OperationalError:
            misses += 1
    say(f"  {time.monotonic() - cut:.1f} s  the guard has asked {ENOUGH_MISSES} times without an answer: db-b, take over!")
    ask("db-b", "select pg_promote()")
    while not any(server == "db-b" for _, _, server, _ in shop.confirmed):
        time.sleep(0.02)
    say(f"  {time.monotonic() - cut:.1f} s  the first order on db-b")
    return {"cut": cut}


def drill(distance: float, sync: bool, quiet: bool = False) -> dict:
    say = (lambda *_: None) if quiet else print
    up(distance, sync)
    say(f"db-b stands {'next door' if distance < 10 else 'far away'} ({distance:g} ms), and db-a {'waits for it before it says yes' if sync else 'does not wait for it'}.\nEight customers order without a break ...")
    shop = Shop()
    time.sleep(6)
    power_cut(shop, say)
    time.sleep(3)
    shop.close()
    before = [c for c in shop.confirmed if c[2] == "db-a"]
    after = [c for c in shop.confirmed if c[2] == "db-b"]
    there = numbers("db-b")
    lost = sorted(n for n, *_ in before if n not in there)
    result = {"per_second": len(before) / 6, "one_order_ms": statistics.median(c[3] for c in before) * 1000, "closed_s": min(c[1] for c in after) - max(c[1] for c in before), "lost": lost}
    say(f"\nNobody could order for {result['closed_s']:.1f} seconds.\n{len(before):,} orders were confirmed by db-a. {len(lost)} of them do not exist on db-b"
        + (f": {', '.join(map(str, lost[:8]))}{' ...' if len(lost) > 8 else ''}\nThese customers have a confirmation, and we know nothing about their order." if lost else ".")
        + ("\nEvery \"yes\" was saved twice, so nothing is lost. But look how long one order took." if sync else ""))
    return result


def compare() -> None:
    print(f"{'':54}{'orders/s':>9}{'one order':>11}{'closed for':>12}{'lost orders':>13}")
    for name, distance, sync in (("next building, does not wait", 1, False), ("next building, waits (RDS Multi-AZ)", 1, True), ("far away, does not wait (read replica, other region)", 100, False), ("far away, waits", 100, True)):
        r = drill(distance, sync, quiet=True)
        print(f"{name:54}{r['per_second']:9.0f}{r['one_order_ms']:8.0f} ms{r['closed_s']:10.1f} s{len(r['lost']):13}")
    print('\n"Closed for" is called RTO, "lost orders" RPO. No setting is best at everything. That is why the client has to choose.')


def split() -> None:
    drill(100, False)
    print("\n--- The power is back. db-a starts. Nobody told it that it is not the boss any more.")
    compose("start", "db-a")
    while True:
        try:
            ask("db-a", "select 1")
            break
        except psycopg.OperationalError:
            time.sleep(0.2)
    status()
    print("\nAn old program still has only the address of db-a, and saves three orders there:")
    for n in (900001, 900002, 900003):
        ask("db-a", "insert into orders (number, customer) values (%s, 'old program')", (n,))
    a, b = numbers("db-a"), numbers("db-b")
    print(f"  only on db-a: {len(a - b)} orders    only on db-b: {len(b - a)} orders    on both: {len(a & b):,}\nThis is called split brain. Both are right and both are wrong, and it gets worse every second.")

    print("\n--- Repair. 1. db-a must stop taking orders, at once")
    ask("db-a", "alter system set default_transaction_read_only = on"), ask("db-a", "select pg_reload_conf()")
    rescued = ask("db-a", "select number, customer, at from orders where number = any(%s) order by number", (sorted(a - b),))
    (HERE / "rescued-orders.csv").write_text("number,customer,at\n" + "".join(f"{n},{c},{t.isoformat()}\n" for n, c, t in rescued))
    print(f"2. Save what only db-a knows: rescued-orders.csv, {len(rescued)} orders. Somebody has to look at them: did the customer order again? Here we take them all")
    for row in rescued:
        ask("db-b", "insert into orders (number, customer, at) values (%s, %s, %s) on conflict do nothing", row)
    print("3. Turn db-a back to the moment when they went different ways (pg_rewind), and let it follow db-b")
    compose("stop", "db-a")
    compose("run", "--rm", "--no-deps", "-T", "--entrypoint", "gosu", "db-a", "postgres", "pg_rewind", "-D", "/var/lib/postgresql/data", "-R", "--source-server", "host=db-b user=meridian dbname=meridian application_name=db-a")
    compose("start", "db-a")
    end = time.monotonic() + 30
    while time.monotonic() < end:
        try:
            if numbers("db-a") == numbers("db-b"):
                break
        except psycopg.Error:
            pass
        time.sleep(0.2)
    print()
    status()


def oops() -> None:
    up()
    ask("db-a", "insert into orders (number, customer) select n, 'before' from generate_series(1, 5000) n")
    compose("exec", "-T", "db-a", "sh", "-c", "rm -rf /archive/base && gosu postgres pg_basebackup -U meridian -c fast -X stream -D /archive/base")
    print("Last night: 5,000 orders, and a backup was made.")
    shop = Shop(first=5001)
    time.sleep(4)
    before = ask("db-a", "select count(*) from orders")[0][0]
    known = numbers("db-a")
    print(f"Today: customers order, now there are {before:,} orders.\n\nA new colleague wants to delete one test order, and forgets the WHERE:  DELETE FROM orders")
    ask("db-a", "DELETE FROM orders")
    time.sleep(0.5)
    print(f"Half a second later the copy, db-b, still knows {len(known & numbers('db-b')):,} of them. A copy repeats every mistake. A copy is not a backup.")
    time.sleep(2)
    shop.close()
    start = time.monotonic()
    after = numbers("db-a")
    print(f"The shop is still open. Since the accident {len(after)} new orders came in. We must not lose these either!\n\n--- 1. When exactly was it? The log knows:")
    line = next(x for x in reversed(compose("logs", "--no-log-prefix", "db-a").splitlines()) if "DELETE FROM orders" in x)
    moment = re.match(r"[\d-]+ [\d:.]+ UTC", line)[0]
    print(f"  {line}")
    ask("db-a", "select pg_switch_wal()")        # close the page of the diary, so that it goes to the archive
    while ask("db-a", "select count(*) from pg_stat_archiver where last_archived_time > now() - interval '3 seconds'") == [(0,)]:
        time.sleep(0.2)
    print("--- 2. A third server starts from last night's backup and reads the diary up to that moment, not further")
    compose("--profile", "restore", "up", "-d", "--wait", "restored", env={"RESTORE_UNTIL": moment})
    while ask("restored", "select pg_is_in_recovery()") == [(True,)]:
        time.sleep(0.2)
    old = ask("restored", "select number, customer, at from orders")
    print(f"  it has {len(old):,} orders, as if nothing had happened")
    print("--- 3. Bring the missing orders back into the open shop. Never put the old state over the new one")
    with psycopg.connect(WHOEVER_TAKES_ORDERS) as db, db.cursor() as cursor:
        cursor.execute("create temp table back (like orders) on commit drop")
        with cursor.copy("copy back from stdin") as pipe:
            [pipe.write_row(row) for row in old]
        cursor.execute("insert into orders select * from back on conflict do nothing")
    print(f"\nNow: {ask('db-a', 'select count(*) from orders')[0][0]:,} orders = {len(old):,} from before the accident + {len(after - {n for n, *_ in old})} from after it.  Time: {time.monotonic() - start:.0f} seconds")


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["up", "status", "drill", "compare", "split", "oops", "down"])
    p.add_argument("--distance", type=float, default=1, help="milliseconds, one way")
    p.add_argument("--sync", action="store_true", help="db-a waits for db-b before it says yes")
    a = p.parse_args()
    if a.what == "up":
        up(a.distance, a.sync), status()
    elif a.what == "drill":
        drill(a.distance, a.sync)
    elif a.what == "down":
        compose("--profile", "restore", "down", "-v", "--timeout", "1")
    else:
        {"status": status, "compare": compare, "split": split, "oops": oops}[a.what]()


if __name__ == "__main__":
    main()
