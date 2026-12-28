"""A stand-in for one copy of the Module 3 backend. It is exactly as fast as the real one was in your load test:
4 requests at the same time, 30 ms each, so about 133 per second. Everything above that waits in a line."""
import asyncio

from fastapi import FastAPI, HTTPException, Request

app = FastAPI()
workers = asyncio.Semaphore(4)
state = {"calls": 0, "down": False, "orders": set()}


async def work() -> None:
    state["calls"] += 1
    if state["down"]:
        raise HTTPException(503, "down")
    async with workers:
        await asyncio.sleep(0.030)


@app.get("/products/{sku}")
async def product(sku: str):
    await work()
    return {"sku": sku, "price_paise": 49_900, "available": 25}


@app.post("/orders", status_code=201)
async def order(request: Request):
    await work()
    state["orders"].add(request.headers["idempotency-key"])  # the same key twice is one order, like in Module 3
    return {"ok": True}


@app.get("/stats")
async def stats():
    return {"calls": state["calls"], "orders": len(state["orders"])}


@app.post("/switch/{position}")
async def switch(position: str):
    state["down"] = position == "off"
    return {"down": state["down"]}
