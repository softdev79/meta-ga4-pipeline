"""How fast is it, and does it stay correct under pressure?

    python tools/loadtest.py                       # 20 clients read and write for 10 seconds
    python tools/loadtest.py --oversell            # 60 customers fight over the last 25 items
"""
from __future__ import annotations

import argparse
import asyncio
import random
import statistics
import sys
import time
import uuid
from collections import Counter
from pathlib import Path

import httpx2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.client import Meridian  # noqa: E402


def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(len(ordered) * p))]


async def traffic(base: str, headers: dict, skus: list[str], clients: int, seconds: float) -> None:
    times: dict[str, list[float]] = {"read list": [], "read order": [], "place order": []}
    answers: Counter = Counter()
    stop = time.monotonic() + seconds

    async def shopper(http):
        last = None
        while time.monotonic() < stop:
            roll = random.random()
            if roll < 0.2:
                name, call = "place order", http.post("/api/orders", headers=headers | {"Idempotency-Key": str(uuid.uuid4())}, json={
                    "customer_id": random.randint(1, 50), "payment_method": "upi", "lines": [{"sku": random.choice(skus), "quantity": 1}]})
            elif roll < 0.6 and last:
                name, call = "read order", http.get(f"/api/orders/{last}", headers=headers)
            else:
                name, call = "read list", http.get("/api/orders", params={"limit": 20}, headers=headers)
            started = time.perf_counter()
            answer = await call
            times[name].append((time.perf_counter() - started) * 1000)
            answers[answer.status_code] += 1
            if name == "place order" and answer.status_code == 201:
                last = answer.json()["id"]
    async with httpx2.AsyncClient(base_url=base, timeout=30, limits=httpx2.Limits(max_connections=clients)) as http:
        await asyncio.gather(*(shopper(http) for _ in range(clients)))
    total = sum(map(len, times.values()))
    print(f"{total} requests in {seconds:.0f}s = {total / seconds:.0f} a second, with {clients} clients. Answers: {dict(answers)}")
    print(f"{'':<12} {'count':>6} {'median':>8} {'p95':>8} {'p99':>8}   (milliseconds)")
    for name, values in times.items():
        if values:
            print(f"{name:<12} {len(values):>6} {statistics.median(values):>8.1f} {percentile(values, .95):>8.1f} {percentile(values, .99):>8.1f}")


async def oversell(client: Meridian, base: str) -> bool:
    row = next(r for r in client.get("/stock", warehouse="BLR", limit=500) if r["available"] > 40 and r["for_sale"])
    client.post("/stock/adjust", {"warehouse": "BLR", "sku": row["sku"], "change": 25 - row["available"], "reason": "load test: leave 25"})
    print(f"{row['name']} ({row['sku']}): 25 left in BLR. 60 customers press Buy at the same moment ...")
    async with httpx2.AsyncClient(base_url=base, timeout=60, limits=httpx2.Limits(max_connections=60)) as http:
        answers = await asyncio.gather(*(http.post(
            "/api/orders", headers=client.headers | {"Idempotency-Key": str(uuid.uuid4())},
            json={"customer_id": n % 50 + 1, "payment_method": "upi", "warehouse": "BLR", "lines": [{"sku": row["sku"], "quantity": 1}]})
            for n in range(60)))
    codes = Counter(a.status_code if a.status_code != 409 else a.json()["code"] for a in answers)
    after = next(r for r in client.get("/stock", warehouse="BLR", q=row["sku"]) if r["sku"] == row["sku"])
    print(f"Answers: {dict(codes)}. Available now: {after['available']}")
    return codes[201] == 25 and codes["out_of_stock"] == 35 and after["available"] == 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--oversell", action="store_true")
    parser.add_argument("--clients", type=int, default=20)
    parser.add_argument("--seconds", type=float, default=10)
    args = parser.parse_args()
    client = Meridian("priya")
    base = str(client.http.base_url)
    if args.oversell:
        good = asyncio.run(oversell(client, base))
        print("PASS  never sold more than we had" if good else "FAIL  the numbers do not add up")
        raise SystemExit(0 if good else 1)
    skus = [r["sku"] for r in client.get("/stock", limit=500) if r["available"] > 100 and r["for_sale"]]
    asyncio.run(traffic(base, client.headers, skus, args.clients, args.seconds))


if __name__ == "__main__":
    main()
