"""Do all open dashboards hear about a change, no matter which copy of the backend they are connected to?

    python tools/live_check.py http://127.0.0.1:8080                 one address, several copies behind it
    python tools/live_check.py http://127.0.0.1:8001 http://...      or the addresses of the copies
"""
import argparse
import asyncio
import json
import os
import uuid

import httpx2 as httpx
import websockets


async def watch(url: str, token: str, got: dict, ready: asyncio.Event) -> None:
    async with websockets.connect(url.replace("http", "ws", 1) + "/api/ws") as socket:
        await socket.send(json.dumps({"token": token, "after": 0}))
        ready.set()
        async for text in socket:
            message = json.loads(text)
            if message["type"] == "order.placed":
                got[message["order_id"]] = got.get(message["order_id"], 0) + 1


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("url", nargs="+")
    parser.add_argument("--dashboards", type=int, default=9)
    parser.add_argument("--orders", type=int, default=10)
    a = parser.parse_args()
    async with httpx.AsyncClient(timeout=20) as http:
        login = await http.post(a.url[0] + "/api/auth/login", json={"username": "priya", "password": os.environ.get("MERIDIAN_DEMO_PASSWORD", "meridian-demo")})
        token = login.raise_for_status().json()["access_token"]
        heard, waiting = [{} for _ in range(a.dashboards)], [asyncio.Event() for _ in range(a.dashboards)]
        tasks = [asyncio.create_task(watch(a.url[n % len(a.url)], token, heard[n], waiting[n])) for n in range(a.dashboards)]
        await asyncio.gather(*(asyncio.wait_for(w.wait(), 10) for w in waiting))
        await asyncio.sleep(1)
        me = {"Authorization": f"Bearer {token}"}
        stock = (await http.get(a.url[0] + "/api/stock", params={"warehouse": "BLR"}, headers=me)).raise_for_status().json()
        sku = max((s for s in stock if s["for_sale"]), key=lambda s: s["available"])["sku"]
        placed = []
        for n in range(a.orders):
            answer = await http.post(a.url[n % len(a.url)] + "/api/orders", headers=me | {"Idempotency-Key": uuid.uuid4().hex},
                                     json={"customer_id": n % 50 + 1, "warehouse": "BLR", "payment_method": "cod", "lines": [{"sku": sku, "quantity": 1}]})
            placed.append(answer.raise_for_status().json()["id"])
        await asyncio.sleep(3)
        for task in tasks:
            task.cancel()
    arrived = sum(order in h for h in heard for order in placed)
    twice = sum(h.get(order, 0) > 1 for h in heard for order in placed)
    print(f"{len(placed)} new orders, {a.dashboards} open dashboards: {arrived} of {len(placed) * a.dashboards} messages arrived, {twice} arrived twice")
    raise SystemExit(arrived != len(placed) * a.dashboards)


asyncio.run(main())
