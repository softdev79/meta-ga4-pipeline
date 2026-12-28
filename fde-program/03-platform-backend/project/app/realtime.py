"""Live updates over WebSocket.

Three things go wrong with a simple `for client in clients: await client.send(...)`:
  1. One dashboard on hotel Wi-Fi is slow, so everybody waits for it.   -> each client has its own small queue
  2. A laptop sleeps for ten minutes and misses events.                 -> it reconnects with "after": last id it saw
  3. The token ends up in server logs because it is in the URL.         -> it travels in the first message instead
"""
from __future__ import annotations

import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import func, select

from . import observability as obs
from .errors import Problem
from .events import as_message
from .models import Event
from .security import read_token

router = APIRouter()
QUEUE_SIZE, REPLAY_LIMIT, HELLO_SECONDS = 200, 500, 5
POLICY_VIOLATION, TRY_AGAIN_LATER = 1008, 1013  # official WebSocket close codes


class Hub:
    def __init__(self) -> None:
        self.queues: dict[WebSocket, asyncio.Queue] = {}

    def join(self, socket: WebSocket) -> asyncio.Queue:
        self.queues[socket] = asyncio.Queue(maxsize=QUEUE_SIZE)
        obs.DASHBOARDS.set(len(self.queues))
        return self.queues[socket]

    def leave(self, socket: WebSocket) -> None:
        self.queues.pop(socket, None)
        obs.DASHBOARDS.set(len(self.queues))

    def broadcast(self, message: dict) -> None:
        for socket, queue in list(self.queues.items()):
            try:
                queue.put_nowait(message)
            except asyncio.QueueFull:  # hopelessly behind: let it go. It will reconnect and ask for what it missed
                while not queue.empty():
                    queue.get_nowait()
                queue.put_nowait(None)
                self.leave(socket)


@router.websocket("/ws")
async def live(socket: WebSocket):
    """Client says {"token": "...", "after": 123}. Server says "ready", then sends every event after 123, then live ones."""
    await socket.accept()
    app = socket.app
    try:
        hello = json.loads(await asyncio.wait_for(socket.receive_text(), HELLO_SECONDS))
        person = read_token(hello["token"], app.state.settings.jwt_secret.get_secret_value())
        after = int(hello.get("after") or 0)
    except (TimeoutError, ValueError, KeyError, TypeError, AttributeError, Problem):
        return await socket.close(POLICY_VIOLATION, "Send your token first")
    except WebSocketDisconnect:
        return None

    queue = app.state.hub.join(socket)  # join BEFORE reading the backlog, so nothing falls into the gap between the two
    reader = None
    try:
        backlog, last = await asyncio.to_thread(_missed, app.state.db, after)
        await socket.send_json({"type": "ready", "user": person.username, "last_id": last, "reset": backlog is None})
        sent = after
        for message in backlog or []:
            await socket.send_json(message)
            sent = message["id"]
        reader = asyncio.create_task(_wait_for_goodbye(socket))
        while True:
            getter = asyncio.create_task(queue.get())
            done, _ = await asyncio.wait({getter, reader}, return_when=asyncio.FIRST_COMPLETED)
            if reader in done:
                getter.cancel()
                return None
            message = getter.result()
            if message is None:
                return await socket.close(TRY_AGAIN_LATER, "You fell too far behind. Reconnect.")
            if message["id"] > sent:  # already part of the backlog? then skip it
                await socket.send_json(message)
    except WebSocketDisconnect:
        return None
    finally:
        app.state.hub.leave(socket)
        if reader:
            reader.cancel()


def _missed(db, after: int) -> tuple[list[dict] | None, int]:
    """Events the client has not seen. None means "too many, or first visit: load the page fresh instead"."""
    with db.read() as s:
        last = s.scalar(select(func.coalesce(func.max(Event.id), 0)))
        if after == 0 or last - after > REPLAY_LIMIT:
            return None, last
        rows = s.scalars(select(Event).where(Event.id > after, Event.published_at.is_not(None)).order_by(Event.id)).all()
        return [as_message(e) for e in rows], last


async def _wait_for_goodbye(socket: WebSocket) -> None:
    try:
        while True:
            await socket.receive_text()
    except (WebSocketDisconnect, RuntimeError):
        return
