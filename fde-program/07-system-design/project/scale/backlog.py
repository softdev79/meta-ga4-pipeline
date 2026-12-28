"""A queue turns "too many at once" into "a little later". But only if the queue has an end, and only for work that may wait."""
from __future__ import annotations

from collections import deque

from .show import bars, table


def rush(minute: float) -> float:
    """Orders per second on the evening of the sale: calm, then a wave that starts at 8 pm (minute 60)."""
    return 1 if minute < 60 else 35 if minute < 75 else 14 if minute < 120 else 5


def drain(per_worker: float, workers: int, minutes: int = 240, scale_to: int | None = None) -> list[tuple[float, float]]:
    """(orders in the queue, minutes until the newest one is done) for every minute."""
    waiting, history = 0.0, []
    for minute in range(minutes):
        speed = per_worker * (scale_to if scale_to and waiting > 500 else workers)
        waiting = max(0.0, waiting + (rush(minute) - speed) * 60)
        history.append((waiting, waiting / speed / 60))
    return history


def impatient(limit: int | None, *, rps: int = 150, capacity: int = 100, patience: float = 5, seconds: int = 120) -> dict:
    """Visitors wait for an answer and leave after 5 seconds. The server does not notice that they left, and works on.

    limit=None: a queue without an end. limit=200: visitor number 201 gets an honest "please try again" at once.
    """
    line, refused, per_second = deque(), 0, []
    for second in range(seconds):
        arriving = rps if second < seconds * 3 // 4 else capacity // 2  # the rush ends after three quarters of the time
        for i in range(arriving):
            if limit is not None and len(line) >= limit:
                refused += 1
            else:
                line.append(second + i / arriving)
        done = [line.popleft() for _ in range(min(capacity, len(line)))]
        per_second.append(sum(second + 1 - came <= patience for came in done))  # the other answers go to people who left
    return {"useful": sum(per_second), "refused": refused, "per_second": per_second}


def main(argv=None) -> None:
    print("The sale starts at minute 60. Orders wait in a queue, workers take them out. One worker handles 2 orders per second.\n")
    rows = []
    for text, workers, scale_to in (("7 workers", 7, None), ("12 workers", 12, None), ("7 workers, 25 when more than 500 wait", 7, 25), ("18 workers, no queue needed", 18, None)):
        h = drain(2, workers, scale_to=scale_to)
        empty = max((i for i, (n, _) in enumerate(h) if n > 1), default=59) + 1
        rows.append([text, f"{max(n for n, _ in h):,.0f}", f"{max(w for _, w in h):.0f} min", f"minute {empty}" if empty > 60 else "never full"])
    print(table(["", "most orders waiting", "longest wait", "queue empty again"], rows))
    h = drain(2, 7)
    print("\nOrders in the queue with 7 workers\n" + bars([h[m][0] for m in range(50, 240, 10)], [f"min {m}" for m in range(50, 240, 10)], 40))
    print("\nNow visitors who wait for a page: 150 come per second, the server can do 100, and everybody leaves after 5 seconds.\n")
    a, b = impatient(None), impatient(200)
    print(table(["", "visitors who got their page", "told at once to try again"], [["a queue without an end", f"{a['useful']:,}", 0], ["at most 200 in the queue", f"{b['useful']:,}", f"{b['refused']:,}"]]))
    print("\nUseful answers per second, a queue without an end\n" + bars(a["per_second"][::8], [f"{s}s" for s in range(0, 120, 8)], 40))
    print("\nUseful answers per second, at most 200 in the queue\n" + bars(b["per_second"][::8], [f"{s}s" for s in range(0, 120, 8)], 40))


if __name__ == "__main__":
    main()
