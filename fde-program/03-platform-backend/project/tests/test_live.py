import pytest
from starlette.websockets import WebSocketDisconnect


def hello(api, user="arjun", after=0):
    api(user)
    return {"token": api.tokens[user], "after": after}


@pytest.mark.parametrize("message", ['{"token": "wrong"}', "{}", "not json", "[]"])
def test_no_token_no_events(client, message):
    with client.websocket_connect("/api/ws") as socket:
        socket.send_text(message)
        with pytest.raises(WebSocketDisconnect) as caught:
            socket.receive_json()
        assert caught.value.code == 1008


def test_a_new_order_appears_on_the_dashboard(client, api, new_order):
    with client.websocket_connect("/api/ws") as socket:
        socket.send_json(hello(api))
        assert socket.receive_json()["type"] == "ready"
        order = new_order()
        event = socket.receive_json()
        assert (event["type"], event["order_id"], event["data"]["status"]) == ("order.placed", order["id"], "placed")


def test_a_laptop_that_slept_gets_what_it_missed(client, api, new_order):
    new_order()
    with client.websocket_connect("/api/ws") as socket:
        socket.send_json(hello(api))
        first = socket.receive_json()
        assert first["reset"] is True  # first visit: load the page the normal way
    missed = [new_order()["id"] for _ in range(3)]
    import time
    time.sleep(0.2)
    with client.websocket_connect("/api/ws") as socket:
        socket.send_json(hello(api, after=first["last_id"]))
        assert socket.receive_json()["reset"] is False
        assert [socket.receive_json()["order_id"] for _ in missed] == missed


def test_one_slow_dashboard_does_not_stop_the_others():
    from app.realtime import QUEUE_SIZE, Hub
    hub = Hub()

    async def scenario():
        fast, slow = hub.join("fast"), hub.join("slow")
        for n in range(QUEUE_SIZE + 5):
            hub.broadcast({"id": n})
            fast.get_nowait()
        assert "slow" not in hub.queues and "fast" in hub.queues
        assert slow.get_nowait() is None
    import asyncio
    asyncio.run(scenario())
