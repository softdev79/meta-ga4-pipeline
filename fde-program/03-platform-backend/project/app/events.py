"""Events: how the rest of the system finds out that something happened.

The problem: "save the order, then tell everyone" are two steps. Crash between them and the order exists but nobody
knows. Tell everyone first, and they may hear about an order that was never saved.

The answer is the *transactional outbox*: write the event into our own database in the same transaction as the change.
A small loop (the relay) then reads new events and delivers them. If it crashes, it starts again and sends the event
a second time. So delivery is "at least once", and every consumer must be safe to call twice.
"""
from __future__ import annotations

import asyncio
import json
import logging

from sqlalchemy import func, select, update

from . import observability as obs
from .consumers import handle_event
from .db import Database, utcnow
from .models import Event

log = logging.getLogger("meridian")


def emit(session, type: str, actor: str, order_id: int | None = None, **data) -> Event:
    """Record that something happened. Nothing is sent yet: that is the relay's job, after the commit."""
    event = Event(type=type, order_id=order_id, data=data, actor=actor, request_id=obs.request_id.get())
    session.add(event)
    return event


def as_message(event: Event) -> dict:
    return {"id": event.id, "type": event.type, "order_id": event.order_id, "data": event.data, "actor": event.actor,
            "created_at": event.created_at.isoformat(), "request_id": event.request_id}


class DirectBus:
    """Runs the consumers right here, in this process. Good for a laptop and for one server."""

    def __init__(self, db: Database):
        self.db = db

    def publish(self, messages: list[dict]) -> None:
        for message in messages:
            handle_event(self.db, message)


class SqsBus:
    """Hands events to Amazon SQS. A separate worker process (app/worker.py) runs the consumers."""

    def __init__(self, queue_url: str, client=None):
        if client is None:
            import boto3
            client = boto3.client("sqs", region_name=queue_url.split(".")[1])
        self.queue_url, self.client = queue_url, client

    def publish(self, messages: list[dict]) -> None:
        for start in range(0, len(messages), 10):  # SQS takes at most ten messages in one call
            batch = messages[start:start + 10]
            answer = self.client.send_message_batch(QueueUrl=self.queue_url, Entries=[
                {"Id": str(m["id"]), "MessageBody": json.dumps(m)} for m in batch])
            if answer.get("Failed"):  # a batch can fail in part, and that is not an exception. Easy to miss!
                raise RuntimeError(f"SQS refused {len(answer['Failed'])} messages: {answer['Failed'][0]}")


class Relay:
    """Moves events from the outbox to the bus and to connected dashboards, in order."""

    def __init__(self, db: Database, bus, hub, seconds: float):
        self.db, self.bus, self.hub, self.seconds = db, bus, hub, seconds

    def deliver_waiting(self, limit: int = 100) -> list[dict]:
        if not self.waiting()[0]:
            return []
        with self.db.begin() as s:
            query = select(Event).where(Event.published_at.is_(None)).order_by(Event.id).limit(limit)
            events = s.scalars(query.with_for_update(skip_locked=True)).all()  # two servers never take the same event
            messages = [as_message(e) for e in events]
        if messages:
            self.bus.publish(messages)
            with self.db.begin() as s:  # only now. Crash before this line and the events are sent again: that is fine
                s.execute(update(Event).where(Event.id.in_([m["id"] for m in messages])).values(published_at=utcnow()))
        return messages

    def waiting(self) -> tuple[int, float]:
        with self.db.read() as s:
            count, oldest = s.execute(select(func.count(), func.min(Event.created_at)).where(Event.published_at.is_(None))).one()
        return count, (utcnow() - oldest).total_seconds() if oldest else 0.0

    async def run_forever(self) -> None:
        while True:
            try:
                messages = await asyncio.to_thread(self.deliver_waiting)
                for message in messages:
                    self.hub.broadcast(message)
                if messages:
                    continue  # there may be more waiting; do not sleep yet
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("relay failed, will try again")
                await asyncio.sleep(1)
            await asyncio.sleep(self.seconds)
