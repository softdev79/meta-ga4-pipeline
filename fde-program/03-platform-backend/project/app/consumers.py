"""Things that react to events. Each one must survive getting the same event twice."""
from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .db import Database
from .models import Event, HandledEvent, RestockRequest, Stock

log = logging.getLogger("meridian")


def watch_stock(session, message: dict) -> None:
    """When an item runs low, open one restock request (and only one) for the warehouse team."""
    for item in message["data"].get("stock", []):
        stock = session.get(Stock, (item["warehouse"], item["sku"]))
        if stock is None or stock.available > stock.reorder_level:
            continue
        already_open = session.scalar(select(RestockRequest.id).where(
            RestockRequest.warehouse == stock.warehouse, RestockRequest.sku == stock.sku, RestockRequest.status == "open"))
        if already_open:
            continue
        amount = max(stock.reorder_level * 5 - stock.available, 1)
        session.add(RestockRequest(warehouse=stock.warehouse, sku=stock.sku, quantity=amount))
        session.add(Event(type="stock.low", actor="system", request_id=message.get("request_id"),
                          data={"warehouse": stock.warehouse, "sku": stock.sku, "available": stock.available, "restock": amount}))


CONSUMERS = {"watch_stock": (watch_stock, {"order.placed", "stock.adjusted"})}


def handle_event(db: Database, message: dict) -> list[str]:
    """Run every consumer that cares about this event. Returns the names of those that did new work."""
    ran = []
    for name, (consumer, types) in CONSUMERS.items():
        if message["type"] not in types:
            continue
        try:
            with db.begin() as s:  # the "I handled it" note and the work itself are saved together
                s.add(HandledEvent(consumer=name, event_id=str(message["id"])))
                s.flush()  # fails here if this consumer has seen this event before
                consumer(s, message)
            ran.append(name)
        except IntegrityError:
            log.info("event already handled", extra={"consumer": name, "event_id": message["id"]})
    return ran
