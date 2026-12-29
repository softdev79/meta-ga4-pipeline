"""Caching: how much memory do you need, and what happens in the second when a popular entry gets too old?"""
from __future__ import annotations

import bisect
import itertools
import random
from collections import OrderedDict

from .show import bars, table


def popular(products: int, rng: random.Random, s: float = 1.0):
    """Few products get most of the visits (Zipf's law). Returns a function that picks a product like real visitors do."""
    total = list(itertools.accumulate(1 / (rank ** s) for rank in range(1, products + 1)))
    return lambda: bisect.bisect_left(total, rng.random() * total[-1])


def hit_rate(size: int, products: int = 50_000, visits: int = 200_000, seed: int = 1) -> float:
    rng, cache, hits = random.Random(seed), OrderedDict(), 0
    pick = popular(products, rng)
    for n in range(visits):
        key = pick()
        if key in cache:
            hits += n >= visits // 4  # the first quarter only fills the cache
            cache.move_to_end(key)
        else:
            cache[key] = True
            if len(cache) > size:
                cache.popitem(last=False)  # throw away what nobody asked for in the longest time (LRU)
    return hits / (visits - visits // 4)


def lifetime(ttl: float, rps: float, products: int = 50_000) -> float:
    """The share of visits that the cache answers, when it has room for everything and each entry lives `ttl` seconds.

    A product with r visits per second gets r x ttl visits during one life of its entry, and only the visit before them had to wait.
    """
    weights = [1 / rank for rank in range(1, products + 1)]
    per_visit = rps / sum(weights)
    return sum(w * (r := w * per_visit) * ttl / (1 + r * ttl) for w in weights) / sum(weights)


def stampede(mode: str, *, rps: int = 1000, ttl: float = 10, query: float = 0.3, seconds: float = 30, seed: int = 3) -> dict:
    """One very popular product. Its cache entry lives `ttl` seconds, and the database needs `query` seconds to build it again.

    naive     everybody who finds no entry asks the database
    one       the first one asks, the others wait for that answer ("single flight")
    stale     the first one asks, the others get the old value meanwhile ("stale while revalidate")
    """
    rng, now, queries, waited = random.Random(seed), 0.0, [], 0.0
    fresh_until, ready_at = 0.0, 0.0  # ready_at: when a running refresh is finished
    has_value = False
    slow = visits = 0
    while now < seconds:
        now += rng.expovariate(rps)
        visits += 1
        if ready_at and now >= ready_at:
            fresh_until, ready_at, has_value = ready_at + ttl, 0.0, True
        if has_value and now < fresh_until:
            continue
        if mode == "naive":
            queries.append(now)
            ready_at = ready_at or now + query
            waited, slow = max(waited, query), slow + 1
            continue
        if not ready_at:
            queries.append(now)
            ready_at = now + query
        if mode == "stale" and has_value:
            continue
        waited, slow = max(waited, ready_at - now), slow + 1
    at_once = max((sum(q <= t < q + query for t in queries) for q in queries), default=0)
    return {"queries": len(queries), "at_once": at_once, "waited_ms": waited * 1000, "slow": slow, "visits": visits}


def expiry(jitter: float, *, keys: int = 5000, ttl: float = 60, seconds: int = 240, seed: int = 5) -> list[int]:
    """5,000 entries were filled in the same minute, for example after a restart. How many must be built again in each 10 seconds?"""
    rng, per_slot = random.Random(seed), [0] * (seconds // 10)
    for _ in range(keys):
        at = rng.random() * 5
        while at < seconds:
            per_slot[int(at // 10)] += 1
            at += ttl * (1 + rng.uniform(-jitter, jitter))
    return per_slot


def main(argv=None) -> None:
    print("How large must the cache be? 50,000 products, visited like in a real shop\n")
    print(table(["cache size", "share of the products", "answered by the cache"],
                [[f"{size:,}", f"{size / 50_000:.0%}", f"{hit_rate(size):.0%}"] for size in (500, 2_500, 5_000, 12_500, 25_000)]))
    print("\nOur 50,000 products need about 10 MB, so everything fits. Then only the lifetime of an entry counts\n")
    print(table(["an entry lives", "normal day, 40 per second", "Black Friday, 2,000 per second"],
                [[text, f"{lifetime(ttl, 40):.0%}", f"{lifetime(ttl, 2000):.0%}"] for ttl, text in ((5, "5 seconds"), (30, "30 seconds"), (60, "1 minute"), (300, "5 minutes"))]))
    print("\nOne popular product, 1,000 visits per second, the entry lives 10 seconds, the database needs 300 ms\n")
    rows = []
    for mode, text in (("naive", "no protection"), ("one", "single flight"), ("stale", "stale while revalidate")):
        r = stampede(mode)
        rows.append([text, f"{r['queries']:,}", f"{r['at_once']:,}", f"{r['slow']:,}", f"{r['waited_ms']:,.0f} ms"])
    print(table(["protection", "database queries in 30 s", "most at the same time", "visitors who waited", "longest wait"], rows))
    for jitter, title in ((0, "Every entry lives exactly 60 seconds"), (0.2, "Every entry lives 48 to 72 seconds (jitter)")):
        slots = expiry(jitter)
        print(f"\n{title}: entries to rebuild, per 10 seconds\n")
        print(bars(slots[:18], [f"{i * 10}s" for i in range(18)], 40))


if __name__ == "__main__":
    main()
