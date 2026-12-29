"""The storefront. Everybody on the internet talks to this service, and only this service talks to the backend.

Each protection has a switch, so that you can see what it is good for:

    CACHE=5          keep an answer for 5 seconds
    SINGLE_FLIGHT=1  when an entry is too old, only one visitor asks the backend, the others wait for that answer
    STALE=60         or they get the old value at once, for at most 60 more seconds. Also when the backend is down.
    QUEUE=1          an order is accepted at once and handed to the backend a little later
    WAITING_ROOM=50  at most 50 requests wait for the backend, number 51 is told to come back in a moment
"""
import asyncio
import os
import random
import time
import uuid
from contextlib import asynccontextmanager

import httpx2 as httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

BACKEND = os.environ.get("BACKEND", "http://127.0.0.1:8701")
CACHE, STALE = float(os.environ.get("CACHE", 0)), float(os.environ.get("STALE", 0))
SINGLE_FLIGHT, QUEUE = os.environ.get("SINGLE_FLIGHT") == "1", os.environ.get("QUEUE") == "1"
WAITING_ROOM = int(os.environ.get("WAITING_ROOM", 1_000_000))

cache: dict[str, tuple[float, dict]] = {}  # sku -> (when we got it, the answer)
flights: dict[str, asyncio.Task] = {}  # sku -> the one call that is on its way
orders: asyncio.Queue = asyncio.Queue()  # in memory. On AWS this is SQS, because a crash must not lose an order.
waiting = 0


async def ask_backend(sku: str) -> dict:
    global waiting
    if waiting >= WAITING_ROOM:
        raise HTTPException(503, "Very busy. Please try again in a moment.", headers={"Retry-After": "2"})
    waiting += 1
    try:
        answer = await app.state.http.get(f"/products/{sku}")
        answer.raise_for_status()
        cache[sku] = (time.monotonic(), answer.json())
        return answer.json()
    except httpx.HTTPError:
        raise HTTPException(502, "The backend does not answer.") from None
    finally:
        waiting -= 1


def fly(sku: str) -> asyncio.Task:
    """Start a call for this product, or join the one that is already running."""
    if sku not in flights:
        flights[sku] = asyncio.create_task(ask_backend(sku))
        flights[sku].add_done_callback(lambda task: (flights.pop(sku), task.exception()))
    return flights[sku]


async def product(sku: str) -> dict:
    if not CACHE:
        return await ask_backend(sku)
    age = time.monotonic() - cache[sku][0] if sku in cache else float("inf")
    if age < CACHE:
        return cache[sku][1]
    if age < CACHE + STALE:
        fly(sku)  # somebody has to fetch the new value, but this visitor does not have to wait for it
        return cache[sku][1]
    return await asyncio.shield(fly(sku)) if SINGLE_FLIGHT else await ask_backend(sku)


async def send(key: str, body: dict) -> bool:
    try:
        return (await app.state.http.post("/orders", json=body, headers={"Idempotency-Key": key})).status_code == 201
    except httpx.HTTPError:
        return False


async def deliver_orders() -> None:
    """The worker behind the queue. It tries until the backend has the order. The key makes repeating safe."""
    while True:
        key, body = await orders.get()
        tries = 0
        while not await send(key, body):
            tries += 1
            await asyncio.sleep(random.uniform(0, min(2, 0.1 * 2 ** tries)))
        orders.task_done()


@asynccontextmanager
async def life(app: FastAPI):
    app.state.http = httpx.AsyncClient(base_url=BACKEND, timeout=30, limits=httpx.Limits(max_connections=None))
    workers = [asyncio.create_task(deliver_orders()) for _ in range(2)]
    yield
    for w in workers:
        w.cancel()
    await app.state.http.aclose()


app = FastAPI(lifespan=life)


@app.get("/products/{sku}")
async def get_product(sku: str):
    return await product(sku)


@app.post("/orders")
async def place_order(request: Request):
    key, body = request.headers.get("idempotency-key") or uuid.uuid4().hex, await request.json()
    if QUEUE:
        orders.put_nowait((key, body))
        return JSONResponse({"status": "accepted", "ticket": key}, 202)  # 202 = "I have it, and I will take care of it"
    if not await send(key, body):
        raise HTTPException(502, "The order was not saved.")
    return JSONResponse({"status": "saved", "ticket": key}, 201)


@app.get("/stats")
async def stats():
    return {"orders_in_queue": orders.qsize(), "products_in_cache": len(cache)}
