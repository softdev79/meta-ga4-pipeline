"""Which server keeps which key? With `hash % servers`, one more server moves nearly everything. A hash ring moves only what it must."""
from __future__ import annotations

import bisect
import hashlib
from collections import Counter

from .show import table


def number(text: str) -> int:
    """The same text always gives the same number, on every computer. (Python's own hash() changes with every start.)"""
    return int.from_bytes(hashlib.blake2b(text.encode(), digest_size=8).digest())


def modulo(key: str, servers: list[str]) -> str:
    return servers[number(key) % len(servers)]


class Ring:
    """Every server stands at many places on a circle. A key belongs to the next server clockwise."""

    def __init__(self, servers: list[str], places: int = 100) -> None:
        self.points = sorted((number(f"{server}#{i}"), server) for server in servers for i in range(places))
        self.numbers = [n for n, _ in self.points]

    def server(self, key: str) -> str:
        return self.points[bisect.bisect(self.numbers, number(key)) % len(self.points)][1]


KEYS = [f"customer-{i}" for i in range(20_000)]


def moved(before, after) -> float:
    """The share of keys that has to move to another server."""
    return sum(before(k) != after(k) for k in KEYS) / len(KEYS)


def uneven(where) -> float:
    """How much more than its fair share does the fullest server have? 1.0 = perfectly even."""
    count = Counter(where(k) for k in KEYS)
    return max(count.values()) / (len(KEYS) / len(count))


def main(argv=None) -> None:
    four, five = [f"cache-{i}" for i in range(1, 5)], [f"cache-{i}" for i in range(1, 6)]
    print("20,000 keys on 4 servers. We add server 5. How many keys must move? (The best possible answer is 20%.)\n")
    rows = [["hash % servers", f"{moved(lambda k: modulo(k, four), lambda k: modulo(k, five)):.0%}", f"{uneven(lambda k: modulo(k, five)):.2f}"]]
    for places in (1, 10, 100, 500):
        a, b = Ring(four, places), Ring(five, places)
        rows.append([f"ring, {places} places per server", f"{moved(a.server, b.server):.0%}", f"{uneven(b.server):.2f}"])
    print(table(["method", "keys that move", "fullest server, 1.0 = fair"], rows))


if __name__ == "__main__":
    main()
