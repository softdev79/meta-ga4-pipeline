"""The crowd. Real visitors do not wait for each other: they keep coming, also when the shop is slow. (Many load tests get this wrong.)"""
from __future__ import annotations

import asyncio
import random
import time
import uuid

import httpx2 as httpx

from scale.cache import popular
from scale.show import percentile

PATIENCE = 2.0  # seconds. After that a visitor is gone.


async def rush(url: str, rps: float, seconds: float, *, products: int = 2000, orders: float = 0.02, seed: int = 1, at: dict | None = None) -> dict:
    """at = {4.0: action}: run an action 4 seconds after the start, for example "switch the backend off"."""
    rng, pick = random.Random(seed), popular(products, random.Random(seed))
    seen, tickets, visits, late = [], [], [], 0.0
    async with httpx.AsyncClient(base_url=url, timeout=PATIENCE, limits=httpx.Limits(max_connections=None, max_keepalive_connections=200)) as http:
        async def visit(is_order: bool) -> None:
            start, ok, key = time.perf_counter(), False, uuid.uuid4().hex
            try:
                if is_order:
                    answer = await http.post("/orders", json={"sku": f"P{pick()}"}, headers={"Idempotency-Key": key})
                else:
                    answer = await http.get(f"/products/P{pick()}")
                ok = answer.status_code < 400
            except httpx.HTTPError:
                pass
            seen.append((is_order, ok, time.perf_counter() - start))
            if is_order and ok:
                tickets.append(key)

        begin, due, plans = time.perf_counter(), 0.0, dict(at or {})
        while due < seconds:
            due += rng.expovariate(rps)
            for moment in [m for m in plans if m <= due]:
                visits.append(asyncio.create_task(plans.pop(moment)()))
            if (pause := due - (time.perf_counter() - begin)) > 0:
                await asyncio.sleep(pause)
            else:
                late = max(late, -pause)
            visits.append(asyncio.create_task(visit(rng.random() < orders)))
        await asyncio.gather(*visits)
    pages, placed = [s for s in seen if not s[0]], [s for s in seen if s[0]]
    good = [t for _, ok, t in pages if ok]
    return {"pages": len(pages), "ok": len(good) / len(pages), "p50": percentile(good, 50) * 1000, "p99": percentile(good, 99) * 1000,
            "orders": len(placed), "accepted": len(tickets), "generator_late": late}
