"""Four ways to share requests between servers, on a day when one server is slow.

A slow server is the normal case, not the exception: a full disk, a backup that runs, a noisy neighbour.
"""
from __future__ import annotations

import heapq
import random

from .show import percentile, table


class Server:
    def __init__(self, workers: int, slowness: float) -> None:
        self.free_at, self.running, self.slowness, self.served = [0.0] * workers, [], slowness, 0

    def busy(self, now: float) -> int:
        while self.running and self.running[0] <= now:
            heapq.heappop(self.running)
        return len(self.running)

    def take(self, now: float, seconds: float) -> float:
        """Work on it as soon as a worker is free. Returns how long the visitor waited in total."""
        start = max(now, heapq.heappop(self.free_at))
        end = start + seconds * self.slowness
        heapq.heappush(self.free_at, end)
        heapq.heappush(self.running, end)
        self.served += 1
        return end - now


def round_robin():
    n = -1

    def pick(servers, now, rng):
        nonlocal n
        n = (n + 1) % len(servers)
        return servers[n]
    return pick


def at_random():
    return lambda servers, now, rng: rng.choice(servers)


def least_busy():
    return lambda servers, now, rng: min(servers, key=lambda s: s.busy(now))


def two_choices():
    """Look at two random servers only and take the better one. Nearly as good as looking at all of them, and much cheaper."""
    return lambda servers, now, rng: min(rng.sample(servers, 2), key=lambda s: s.busy(now))


STRATEGIES = {"round robin": round_robin, "random": at_random, "least busy": least_busy, "two choices": two_choices}


def simulate(strategy, *, servers=10, workers=8, rps=1000, seconds=60, slow=4.0, seed=7) -> dict:
    rng, pick = random.Random(seed), strategy()
    farm = [Server(workers, slow if i == 0 else 1.0) for i in range(servers)]
    now, waits = 0.0, []
    while now < seconds:
        now += rng.expovariate(rps)
        waits.append(pick(farm, now, rng).take(now, rng.lognormvariate(-3.1, 0.4)))  # about 50 ms of work
    return {"p50": percentile(waits, 50) * 1000, "p99": percentile(waits, 99) * 1000, "slow_share": farm[0].served / len(waits)}


def main(argv=None) -> None:
    print("10 servers, 1,000 requests per second, server 1 is four times slower than the others\n")
    rows = []
    for name, strategy in STRATEGIES.items():
        r = simulate(strategy)
        rows.append([name, f"{r['p50']:,.0f} ms", f"{r['p99']:,.0f} ms", f"{r['slow_share']:.1%}"])
    print(table(["strategy", "half of all below", "99% below", "sent to the slow server"], rows))
    print("\nThe same without a slow server\n")
    print(table(["strategy", "half of all below", "99% below"], [[n, f"{(r := simulate(s, slow=1.0))['p50']:,.0f} ms", f"{r['p99']:,.0f} ms"] for n, s in STRATEGIES.items()]))


if __name__ == "__main__":
    main()
