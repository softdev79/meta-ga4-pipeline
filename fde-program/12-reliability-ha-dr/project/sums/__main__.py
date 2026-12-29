"""Five small calculators for the question "how reliable is that?". No installation, only Python.

    python -m sums chain                 parts in a row, parts side by side: what do the nines really mean?
    python -m sums budget [--slo 99.9]   how much may go wrong in a month, and how fast do we use it up?
    python -m sums alarms                a month with small and big troubles: which alarm rule wakes us at the right time?
    python -m sums cells                 one customer breaks everything he touches. How many others does he take with him?
    python -m sums overload              twice as many visitors as we can serve. Who gets an answer?
"""
from __future__ import annotations

import argparse
import itertools
import math
import random

YEAR = 365 * 24 * 60                              # minutes


def table(head: list[str], rows: list[list]) -> str:
    rows = [[str(c) for c in r] for r in rows]
    wide = [max(len(r[i]) for r in [head, *rows]) for i in range(len(head))]
    line = lambda r: "  ".join(c.ljust(w) if i == 0 else c.rjust(w) for i, (c, w) in enumerate(zip(r, wide)))
    return "\n".join([line(head), "  ".join("-" * w for w in wide), *map(line, rows)])


def words(minutes: float) -> str:
    return f"{minutes * 60:.0f} seconds" if minutes < 1 else f"{minutes:.0f} minutes" if minutes < 120 else f"{minutes / 60:.0f} hours" if minutes < 72 * 60 else f"{minutes / 1440:.1f} days"


# ---- chain ----

def in_a_row(*parts: float) -> float:
    """All of them must work."""
    return math.prod(parts)


def side_by_side(part: float, copies: int = 2) -> float:
    """One of them must work. True only if they really fail for different reasons."""
    return 1 - (1 - part) ** copies


def chain() -> str:
    server, database, partner, front = 0.99, 0.999, 0.995, 0.9999
    shops = [("one server, one database, we wait for the payment partner", in_a_row(front, server, database, partner)),
             ("two servers", in_a_row(front, side_by_side(server), database, partner)),
             ("two servers, database with a second copy", in_a_row(front, side_by_side(server), side_by_side(database), partner)),
             ("... and we do not wait for the partner (queue, later)", in_a_row(front, side_by_side(server), side_by_side(database)))]
    nines = [[f"{p:g}%", words(YEAR * (1 - p / 100)), words(YEAR / 12 * (1 - p / 100))] for p in (99, 99.5, 99.9, 99.95, 99.99)]
    return (table(["promise", "away per year", "away per month"], nines) + f"\n\nOur parts: front door {front:.2%}, one server {server:.1%}, one database {database:.1%}, payment partner {partner:.1%}\n\n"
            + table(["our shop", "works", "away per year"], [[n, f"{p:.3%}", words(YEAR * (1 - p))] for n, p in shops])
            + "\n\nParts in a row make it worse, copies make it better. The weakest part that we must wait for decides.")


# ---- budget ----

def budget(slo: float, requests: int = 3_456_000, days: int = 30) -> str:
    allowed = 1 - slo / 100
    total = requests * days
    rows = []
    for name, share in (("everything is dead", 1.0), ("every 10th request fails", 0.1), ("every 100th", 0.01), ("one in a thousand", 0.001)):
        burn = share / allowed
        rows.append([name, f"{burn:.1f} x", "never" if burn <= 1 else words(days * 1440 / burn)])
    return (f"Promise: {slo:g}% of the requests get a good answer within {days} days.\nBudget: {total * allowed:,.0f} of {total:,} requests may fail. Or {words(days * 1440 * allowed)} in which nothing works.\n\n"
            + table(["what goes wrong", "burn rate", "budget is empty after"], rows)
            + "\n\nBurn rate 1 means: the budget lasts exactly until the end. Budget left? Then bring out new things. Budget empty? Then repair first.")


# ---- alarms ----

def month(seed: int = 7) -> tuple[list[float], list[tuple[int, int, str]]]:
    """Error share for each minute of 30 days, and the troubles that a person should have known about."""
    r = random.Random(seed)
    errors = [r.choice([0, 0, 0, 0.0002, 0.0004]) for _ in range(30 * 1440)]
    for _ in range(45):                           # tiny hiccups: one bad minute, gone before anybody could look
        errors[r.randrange(len(errors))] = r.uniform(0.01, 0.04)
    troubles = [(4 * 1440 + 130, 25, 0.60, "payments broken for 25 minutes, at night"), (13 * 1440 + 700, 9 * 60, 0.012, "1.2% errors for nine hours after a release"), (22 * 1440 + 900, 8, 1.0, "everything away for 8 minutes")]
    for start, length, share, _ in troubles:
        errors[start:start + length] = [share] * length
    return errors, [(start, length, name) for start, length, _, name in troubles]


def alarms(slo: float = 99.9) -> str:
    errors, troubles = month()
    sums = [0.0, *itertools.accumulate(errors)]
    mean = lambda end, minutes: (sums[end + 1] - sums[max(0, end + 1 - minutes)]) / min(minutes, end + 1)
    allowed = 1 - slo / 100
    burns = lambda t, long, short, rate: mean(t, long) > rate * allowed and mean(t, short) > rate * allowed
    rules = {"any minute above 1% errors": lambda t: errors[t] > 0.01,
             "above 1% for ten minutes": lambda t: min(errors[max(0, t - 9):t + 1]) > 0.01,
             "average of a day above the promise": lambda t: mean(t, 1440) > allowed,
             "burn rate: fast (1 h) or slow (6 h)": lambda t: burns(t, 60, 5, 14.4) or burns(t, 360, 30, 6)}
    rows = []
    for name, rule in rules.items():
        calls, last, quiet = [], False, -10_000
        for t in range(len(errors)):
            now = rule(t)
            if now and not last and t > quiet:
                calls.append(t)
                quiet = t + 60                    # at most one call per hour
            last = now
        cells = []
        for start, length, _ in troubles:
            first = next((c for c in calls if start <= c < start + length + 120), None)
            cells.append("not seen" if first is None else f"after {first - start + 1} min")
        false = sum(not any(start <= c < start + length + 1500 for start, length, _ in troubles) for c in calls)
        rows.append([name, len(calls), false, *cells])
    return (f"30 days, promise {slo:g}%. Three real troubles: A = {troubles[0][2]}, B = {troubles[1][2]}, C = {troubles[2][2]}\n\n"
            + table(["rule", "calls", "for nothing", "A", "B", "C"], rows)
            + "\n\nA rule that calls for nothing teaches people to ignore it. The burn rate asks the right question: are we using up the budget much too fast?")


# ---- cells ----

def cells(customers: int = 8_000, servers: int = 8) -> str:
    r = random.Random(3)
    bad = 0                                       # customer number 0 sends something that kills every server that touches it
    everybody = {c: set(range(servers)) for c in range(customers)}
    four = {c: {2 * (c % 4), 2 * (c % 4) + 1} for c in range(customers)}
    hands = list(itertools.combinations(range(servers), 2))
    shuffled = {c: set(r.choice(hands)) for c in range(customers)}
    rows = []
    for name, plan in (("everybody uses all 8 servers", everybody), ("4 cells with 2 servers each", four), (f"each customer gets his own hand of 2 ({len(hands)} different hands)", shuffled)):
        dead = plan[bad]
        gone = sum(not plan[c] - dead for c in range(1, customers))
        half = sum(bool(plan[c] & dead) and bool(plan[c] - dead) for c in range(1, customers))
        rows.append([name, f"{gone / customers:.1%}", f"{half / customers:.1%}"])
    return (f"{customers:,} customers, {servers} servers. One customer sends a request that kills each server it reaches, again and again.\n\n"
            + table(["how we share the servers", "have nothing left", "have only one server left"], rows)
            + "\n\nWith 100 servers and hands of 5 there are 75 million different hands. Then almost nobody shares a whole hand with the bad customer.")


# ---- overload ----

KINDS = [("pay", 0.05, 1), ("place an order", 0.10, 1), ("look at an order", 0.25, 2), ("look at products", 0.40, 3), ("numbers for the dashboard", 0.20, 4)]      # name, share of the visits, importance


def overload(capacity: int = 200, arriving: int = 400, seconds: int = 60) -> str:
    def run(way: str) -> dict:
        r, queue, good, asked = random.Random(5), [], {k: 0 for k, *_ in KINDS}, {k: 0 for k, *_ in KINDS}
        level = 4.0
        for now in range(seconds * 10):           # steps of a tenth of a second
            new = [r.choices(KINDS, [k[1] for k in KINDS])[0] for _ in range(arriving // 10)]
            for name, _, rank in new:
                asked[name] += 1
                if way == "importance" and rank > level:
                    continue                      # "please come back later", at once and cheap
                if way == "short queue" and len(queue) >= capacity // 2:
                    continue
                queue.append((now, name, rank))
            if way == "importance":               # too long a queue: let fewer kinds in. Empty: let more kinds in
                level = max(1.0, level - 0.2) if len(queue) > capacity // 4 else min(4.0, level + 0.02)
            for came, name, _ in queue[:capacity // 10]:
                good[name] += now - came <= 20    # after two seconds nobody waits any more, but the server works on it anyway
            queue = queue[capacity // 10:]
        return {k: good[k] / asked[k] for k in good}

    ways = [("we let everybody wait", "wait"), ("a short queue, the others get \"later\" at once", "short queue"), ("the unimportant ones get \"later\" first", "importance")]
    results = [(name, run(way)) for name, way in ways]
    return (f"The server can do {capacity} requests per second, {arriving} arrive. After 2 seconds a visitor has given up. Good answers:\n\n"
            + table(["", *[k for k, *_ in KINDS]], [[name, *[f"{v:.0%}" for v in got.values()]] for name, got in results])
            + "\n\nWe cannot serve everybody. But we can choose who gets an answer. Decide it with the client BEFORE the bad day: that list is the plan for graceful degradation.")


def main() -> None:
    p = argparse.ArgumentParser(prog="sums", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["chain", "budget", "alarms", "cells", "overload"])
    p.add_argument("--slo", type=float, default=99.9)
    a = p.parse_args()
    print({"chain": chain, "budget": lambda: budget(a.slo), "alarms": lambda: alarms(a.slo), "cells": cells, "overload": overload}[a.what]())


if __name__ == "__main__":
    main()
