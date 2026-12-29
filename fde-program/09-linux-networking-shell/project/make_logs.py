"""Make a web server log for practice: one busy day at Meridian, with a slow page, 9 bad minutes and somebody who guesses passwords.

    python3 make_logs.py access.log        always the same file, so you can compare your results with the lab
"""
import random
import sys
from datetime import UTC, datetime, timedelta

PAGES = [("GET", "/api/orders", 40, 120), ("GET", "/api/orders/{n}", 25, 45), ("GET", "/api/stock", 12, 60), ("POST", "/api/orders", 10, 180), ("GET", "/api/ops/kpis", 8, 700), ("POST", "/api/auth/login", 5, 250)]


def lines(seed: int = 9, size: int = 24_000) -> list[str]:
    rng, day = random.Random(seed), datetime(2026, 11, 26, tzinfo=UTC)
    visitors = [f"10.20.{rng.randint(1, 9)}.{rng.randint(2, 250)}" for _ in range(300)]
    out = []

    def add(when, who, method, path, status, ms):
        out.append((when, f'{who} - - [{when:%d/%b/%Y:%H:%M:%S} +0000] "{method} {path} HTTP/1.1" {status} {rng.randint(120, 9000)} "-" "Mozilla/5.0" {ms / 1000:.3f}'))

    for _ in range(size):
        when = day + timedelta(seconds=min(86399, max(0, rng.gauss(50_000, 14_000))))
        method, path, _, typical = rng.choices(PAGES, [p[2] for p in PAGES])[0]
        ms, status = typical * rng.lognormvariate(0, 0.5), 200
        if when.hour == 14 and 7 <= when.minute < 16 and path.startswith("/api/orders") and rng.random() < 0.6:   # the database was full
            status, ms = 503, 30_000 * rng.uniform(0.9, 1)
        elif path.endswith("login") and rng.random() < 0.06:
            status = 401
        elif rng.random() < 0.002:
            status = 500
        add(when, rng.choice(visitors), method, path.format(n=rng.randint(100_000, 106_000)) + ("?limit=50" if path == "/api/orders" and method == "GET" else ""), status, ms)
    start = day + timedelta(hours=3, minutes=12)
    for n in range(340):
        add(start + timedelta(seconds=2 * n), "203.0.113.77", "POST", "/api/auth/login", 200 if n == 339 else 401, 240)
    for n in range(45):
        add(start + timedelta(hours=5, seconds=30 * n), "198.51.100.23", "POST", "/api/auth/login", 401, 230)
    return [text for _, text in sorted(out)]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        f.write("\n".join(lines()) + "\n")
    print(f"wrote {sys.argv[1]}")
