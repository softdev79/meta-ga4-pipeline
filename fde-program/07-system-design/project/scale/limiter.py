"""Rate limits: how many requests may one client send? Three ways to count, and only two of them keep the promise."""
from __future__ import annotations

from collections import deque

from .show import table


class FixedWindow:
    """100 per minute, and the counter starts again at every full minute."""

    def __init__(self, limit: int, seconds: float) -> None:
        self.limit, self.seconds, self.window, self.count = limit, seconds, None, 0

    def allow(self, now: float) -> bool:
        if (window := now // self.seconds) != self.window:
            self.window, self.count = window, 0
        self.count += 1
        return self.count <= self.limit


class SlidingLog:
    """100 in the last 60 seconds, whenever you look. Exact, but it remembers the time of every request."""

    def __init__(self, limit: int, seconds: float) -> None:
        self.limit, self.seconds, self.times = limit, seconds, deque()

    def allow(self, now: float) -> bool:
        while self.times and self.times[0] <= now - self.seconds:
            self.times.popleft()
        if len(self.times) >= self.limit:
            return False
        self.times.append(now)
        return True


class TokenBucket:
    """A bucket with room for `burst` coins gets `rate` new coins per second. Every request takes one. Two numbers per client, that is all."""

    def __init__(self, rate: float, burst: float) -> None:
        self.rate, self.burst, self.coins, self.seen = rate, burst, burst, 0.0

    def allow(self, now: float) -> bool:
        self.coins = min(self.burst, self.coins + (now - self.seen) * self.rate)
        self.seen = now
        if self.coins < 1:
            return False
        self.coins -= 1
        return True


def let_in(limiter, times: list[float]) -> list[float]:
    return [t for t in times if limiter.allow(t)]


def worst_second(times: list[float]) -> int:
    return max((sum(t <= u < t + 1 for u in times) for t in times), default=0)


LIMITERS = {"fixed window": lambda: FixedWindow(100, 60), "sliding window": lambda: SlidingLog(100, 60), "token bucket": lambda: TokenBucket(100 / 60, 20)}


def main(argv=None) -> None:
    clever = [59.0 + i / 100 for i in range(100)] + [60.0 + i / 100 for i in range(100)]  # just before and just after the full minute
    calm = [i * 0.7 for i in range(170)]  # a normal client, a request every 0.7 seconds for two minutes
    rows = []
    for name, make in LIMITERS.items():
        a, b = let_in(make(), clever), let_in(make(), calm)
        rows.append([name, f"{len(a)} of 200", worst_second(a), f"{len(b)} of 170"])
    print("The rule: 100 requests per minute. A clever client sends 200 requests around the full minute. A calm client sends one every 0.7 seconds.\n")
    print(table(["method", "clever client gets", "worst second", "calm client gets"], rows))


if __name__ == "__main__":
    main()
