import asyncio

import httpx2 as httpx
import pytest

from rehearsal import shop


@pytest.fixture
def world(monkeypatch):
    """The real shop with a backend that we control."""
    state = {"calls": 0, "down": False, "saved": []}

    async def backend(request):
        state["calls"] += 1
        await asyncio.sleep(0.02)
        if state["down"]:
            return httpx.Response(503)
        if request.method == "POST":
            state["saved"].append(request.headers["idempotency-key"])
            return httpx.Response(201, json={})
        return httpx.Response(200, json={"n": state["calls"]})

    def play(story, **switches):
        for name, value in {"CACHE": 0, "STALE": 0, "SINGLE_FLIGHT": False, "QUEUE": False, "WAITING_ROOM": 10**6, **switches}.items():
            monkeypatch.setattr(shop, name, value)
        shop.cache.clear()
        shop.flights.clear()

        async def go():
            monkeypatch.setattr(shop, "orders", asyncio.Queue())
            async with shop.life(shop.app):
                shop.app.state.http = httpx.AsyncClient(base_url="http://backend", transport=httpx.MockTransport(backend))
                async with httpx.AsyncClient(base_url="http://shop", transport=httpx.ASGITransport(shop.app)) as visitor:
                    return await story(visitor, state)
        return asyncio.run(go())
    return play


async def together(visitor, n=20):
    return [r.status_code for r in await asyncio.gather(*(visitor.get("/products/P1") for _ in range(n)))]


def test_single_flight(world):
    async def story(visitor, state):
        assert await together(visitor) == [200] * 20
        return state["calls"]
    assert world(story, CACHE=5) == 20
    assert world(story, CACHE=5, SINGLE_FLIGHT=True) == 21  # one more call, for 20 more visitors


def test_stale_answers_hide_an_outage(world):
    async def story(visitor, state):
        first = (await visitor.get("/products/P1")).json()
        state["down"] = True
        await asyncio.sleep(0.06)
        return [(r.status_code, r.json() == first) for r in [await visitor.get("/products/P1") for _ in range(3)]]
    assert world(story, CACHE=0.05, SINGLE_FLIGHT=True, STALE=60) == [(200, True)] * 3


def test_waiting_room(world):
    async def story(visitor, state):
        codes = await together(visitor)
        return codes.count(200), codes.count(503)
    assert world(story, WAITING_ROOM=5) == (5, 15)


def test_queue_delivers_after_an_outage(world):
    async def story(visitor, state):
        state["down"] = True
        codes = [(await visitor.post("/orders", json={}, headers={"Idempotency-Key": f"key-{i}"})).status_code for i in range(5)]
        await asyncio.sleep(0.1)
        state["down"] = False
        await asyncio.wait_for(shop.orders.join(), 5)
        return codes, sorted(state["saved"])
    assert world(story, QUEUE=True) == ([202] * 5, [f"key-{i}" for i in range(5)])
