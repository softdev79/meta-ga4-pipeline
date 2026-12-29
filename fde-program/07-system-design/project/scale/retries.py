"""The backend is down for 10 seconds. The way our clients try again decides whether it can get up."""
from __future__ import annotations

import heapq
import random

from .show import bars, table


def wait(policy: str, n: int, rng: random.Random) -> float:
    """Seconds until try number n + 1."""
    if policy == "at once":
        return 0.2
    longest = min(10, 0.2 * 2 ** n)
    return longest if policy == "backoff" else rng.uniform(0, longest)  # jitter: a random moment between now and then


def outage(policy: str, *, clients_per_second: int = 100, capacity: int = 150, down=(10, 20), seconds: int = 60, tries: int = 12, seed: int = 11) -> dict:
    """Clients arrive all the time. The backend answers `capacity` calls per second, and none at all while it is down."""
    rng, calls, done_in, gave_up = random.Random(seed), [0] * seconds, [0] * seconds, 0
    waiting = [(i / clients_per_second, i, 1) for i in range(clients_per_second * seconds)]  # (time, client, number of the try)
    heapq.heapify(waiting)
    while waiting:
        now, client, n = heapq.heappop(waiting)
        if (second := int(now)) >= seconds:
            continue
        calls[second] += 1
        if not down[0] <= now < down[1] and done_in[second] < capacity:
            done_in[second] += 1
        elif n >= tries:
            gave_up += 1
        else:
            heapq.heappush(waiting, (now + wait(policy, n, rng), client, n + 1))
    return {"calls": calls, "worst": max(calls), "gave_up": gave_up}


def everybody_at_once(policy: str, *, clients: int = 2000, capacity: int = 20, seed: int = 11) -> dict:
    """2,000 open pages lose their connection in the same moment, and all of them want it back. Time is cut into tenths of a second."""
    rng, calls, last = random.Random(seed), {}, 0.0
    waiting = [(0.0, i, 1) for i in range(clients)]
    done: dict[int, int] = {}
    while waiting:
        now, client, n = heapq.heappop(waiting)
        slot = int(now * 10)
        calls[slot] = calls.get(slot, 0) + 1
        if done.get(slot, 0) < capacity:
            done[slot] = done.get(slot, 0) + 1
            last = now
        else:
            heapq.heappush(waiting, (now + wait(policy, n, rng), client, n + 1))
    return {"calls": sum(calls.values()), "worst": max(n for slot, n in calls.items() if slot > 0), "last": last}


NAMES = {"at once": "again after 0.2 seconds", "backoff": "backoff: 0.4, 0.8, 1.6 ... seconds", "jitter": "backoff with jitter"}


def main(argv=None) -> None:
    results = {name: outage(policy) for policy, name in NAMES.items()}
    print("100 clients per second. The backend can answer 150 per second, and is down from second 10 to second 20.\n")
    print(table(["the clients try again", "most calls in one second", "clients who gave up"], [[name, f"{r['worst']:,}", f"{r['gave_up']:,}"] for name, r in results.items()]))
    for name, r in list(results.items())[:2]:
        print(f"\nCalls per second, {name}\n" + bars(r["calls"][8:40:2], [f"{i}s" for i in range(8, 40, 2)], 40))

    print("\n2,000 pages lose their connection in the same moment. The server accepts 200 per second.\n")
    rows = [[name, f"{(r := everybody_at_once(policy))['calls']:,}", f"{r['worst']:,}", f"{r['last']:.0f} s"] for policy, name in NAMES.items()]
    print(table(["the clients try again", "calls in total", "most in a tenth of a second", "last page is back after"], rows))


if __name__ == "__main__":
    main()
