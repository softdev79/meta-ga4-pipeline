"""Three small experiments. Do not believe the lesson, measure it.

    python tools/measure.py batches     how big should one batch be?
    python tools/measure.py pages       OFFSET or bookmark: what does page 1,000 cost?
    python tools/measure.py memory      read everything at once, or as a stream?
"""
from __future__ import annotations

import sqlite3
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from meridian_ingest.config import Settings  # noqa: E402
from meridian_ingest.pipeline import run  # noqa: E402
from meridian_ingest.target import Target  # noqa: E402


def batches(sizes=(1, 10, 100, 500, 2000)) -> list[tuple[int, float]]:
    """The whole nightly run with different batch sizes. Every batch is one transaction on the disk."""
    results = []
    print("batch size   seconds   transactions")
    for size in sizes:
        with tempfile.TemporaryDirectory() as folder:
            target = Target(f"sqlite:///{folder}/landing.db")
            start = time.perf_counter()
            report = run(Settings().open_source(), target, batch_size=size)
            seconds = time.perf_counter() - start
            target.engine.dispose()
        results.append((size, seconds))
        print(f"{size:>10}   {seconds:>7.1f}   {-(-report.read // size):>12,}")
    return results


def pages(rows=1_000_000, size=1000, at=(1, 250, 500, 750, 999)) -> list[tuple[int, float, float]]:
    """A table with a million orders. We read one page of 1,000 rows near the beginning and near the end."""
    results = []
    with tempfile.TemporaryDirectory() as folder:
        con = sqlite3.connect(f"{folder}/big.db")
        con.execute("CREATE TABLE orders (row_ver INTEGER PRIMARY KEY, status TEXT, total_paise INTEGER)")
        con.executemany("INSERT INTO orders VALUES (?, 'paid', ?)", ((n, n * 7 % 90_000) for n in range(1, rows + 1)))
        con.commit()
        print("page   OFFSET (ms)   bookmark (ms)")
        for page in at:
            skip = (page - 1) * size
            slow = best(lambda skip=skip: con.execute("SELECT * FROM orders ORDER BY row_ver LIMIT ? OFFSET ?", (size, skip)).fetchall())
            fast = best(lambda skip=skip: con.execute("SELECT * FROM orders WHERE row_ver > ? ORDER BY row_ver LIMIT ?", (skip, size)).fetchall())
            results.append((page, slow, fast))
            print(f"{page:>4}   {slow:>11.2f}   {fast:>13.2f}")
        con.close()
    return results


def memory() -> tuple[float, float]:
    """The highest amount of memory while we read all orders with their lines."""
    source = Settings().open_source()
    everything = peak(lambda: [row for batch in source.stream("orders", size=500) for row in batch])
    stream = peak(lambda: sum(len(batch) for batch in source.stream("orders", size=500)))
    print(f"everything in one list: {everything:6.1f} MB\nas a stream:            {stream:6.1f} MB")
    return everything, stream


def best(action, tries=5) -> float:
    times = []
    for _ in range(tries):
        start = time.perf_counter()
        action()
        times.append((time.perf_counter() - start) * 1000)
    return min(times)


def peak(action) -> float:
    tracemalloc.start()
    action()
    highest = tracemalloc.get_traced_memory()[1] / 1e6
    tracemalloc.stop()
    return highest


if __name__ == "__main__":
    experiments = {"batches": batches, "pages": pages, "memory": memory}
    if len(sys.argv) != 2 or sys.argv[1] not in experiments:
        sys.exit(__doc__)
    experiments[sys.argv[1]]()
