"""See the live events in your terminal, like the dashboard does.

    python tools/watch.py                 # only what happens from now on
    python tools/watch.py --after 17      # first everything after event 17, then live
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

import websockets

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.client import Meridian  # noqa: E402


async def watch(after: int) -> None:
    shop = Meridian("arjun")
    address = str(shop.http.base_url).replace("http", "ws", 1).rstrip("/") + "/api/ws"
    async with websockets.connect(address) as socket:
        await socket.send(json.dumps({"token": shop.headers["Authorization"].removeprefix("Bearer "), "after": after}))
        async for text in socket:
            message = json.loads(text)
            if message["type"] == "ready":
                print(f"connected as {message['user']}, last event is {message['last_id']}", flush=True)
            else:
                print(f"{message['id']:>6}  {message['type']:<18} order {message['order_id'] or '-'}  by {message['actor']}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--after", type=int, default=0)
    try:
        asyncio.run(watch(parser.parse_args().after))
    except KeyboardInterrupt:
        pass
