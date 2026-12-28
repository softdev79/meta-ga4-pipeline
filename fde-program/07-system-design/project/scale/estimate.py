"""The envelope calculation. Do this before you draw a single box: the numbers decide which boxes you need."""
from __future__ import annotations

import argparse
import math

SECONDS = 86_400


def estimate(daily_requests: int = 3_456_000, peak_factor: float = 50, orders_per_day: int = 20_000, one_copy: float = 130, busy: float = 0.6,
             latency_ms: float = 60, hit_rate: float = 0.95, write_share: float = 0.02, order_bytes: int = 1_500, page_bytes: int = 4_000) -> dict:
    """one_copy: requests per second that one copy of the backend survived in your own load test (Module 3).
    busy: how much of that you dare to use. A server that runs at 100% has no room for the next surprise."""
    normal = daily_requests / SECONDS
    peak = normal * peak_factor
    writes, reads = peak * write_share, peak * (1 - write_share)
    behind_cache = writes + reads * (1 - hit_rate)
    copies = lambda rps: max(2, math.ceil(rps / (one_copy * busy)))  # never fewer than two: one may break
    return {
        "normal_rps": normal, "peak_rps": peak, "peak_writes": writes, "orders_avg": orders_per_day * peak_factor / SECONDS,
        "at_the_same_time": peak * latency_ms / 1000,  # Little's law: people inside = arrivals per second x time inside
        "copies_without_cache": copies(peak), "rps_behind_cache": behind_cache, "copies_with_cache": copies(behind_cache),
        "gb_per_year": orders_per_day * 365 * order_bytes / 1e9, "mbit_out": peak * page_bytes * 8 / 1e6,
    }


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="scale estimate", description=__doc__)
    p.add_argument("--daily-requests", type=int, default=3_456_000)
    p.add_argument("--peak-factor", type=float, default=50)
    p.add_argument("--orders-per-day", type=int, default=20_000)
    p.add_argument("--one-copy", type=float, default=130, help="requests per second of one backend copy, from your own load test")
    p.add_argument("--latency-ms", type=float, default=60)
    p.add_argument("--hit-rate", type=float, default=0.95)
    a = p.parse_args(argv)
    e = estimate(a.daily_requests, a.peak_factor, a.orders_per_day, a.one_copy, latency_ms=a.latency_ms, hit_rate=a.hit_rate)
    print(f"""Traffic
  normal day      {e['normal_rps']:>8,.0f} requests per second   ({a.daily_requests:,} per day / 86,400 seconds)
  Black Friday    {e['peak_rps']:>8,.0f} requests per second   ({a.peak_factor:g} times more)
  of these        {e['peak_writes']:>8,.0f} change something          (2%)
  orders          {e['orders_avg']:>8,.1f} per second on average    (plan for 3 times more in the busiest minute)
  in the system   {e['at_the_same_time']:>8,.0f} requests at any moment    (Little's law: {e['peak_rps']:,.0f} per second x {a.latency_ms / 1000:g} seconds)
Backend copies    (one copy survived {a.one_copy:g} requests per second, and we use 60% of that)
  no cache        {e['copies_without_cache']:>8,}
  with a cache    {e['copies_with_cache']:>8,}                         (the cache answers {a.hit_rate:.0%} of the reads, {e['rps_behind_cache']:,.0f} per second stay)
Size
  orders          {e['gb_per_year']:>8,.1f} GB per year
  network         {e['mbit_out']:>8,.0f} Mbit per second at the peak""")


if __name__ == "__main__":
    main()
