from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Request
from sqlalchemy import func, select

from ..db import utcnow
from ..models import Event, Order, Refund, Stock
from ..schemas import EventOut
from ..security import Me
from .deps import Db

router = APIRouter(prefix="/ops", tags=["operations"])
LATE_AFTER_HOURS = 24


@router.get("/kpis")
def kpis(request: Request, db: Db, _: Me) -> dict:
    """The numbers Arjun asks for every morning, in one call. Every open dashboard asks again and again, so a shared cache helps here."""
    return request.app.state.cache.remember("ops:kpis", 3, lambda: count_everything(db))


def count_everything(db) -> dict:
    now = utcnow()
    day_ago = now - timedelta(hours=24)
    with db.read() as s:
        by_status = dict(s.execute(select(Order.status, func.count()).group_by(Order.status)).all())
        orders_24h, value_24h = s.execute(select(func.count(), func.coalesce(func.sum(Order.total_paise), 0)).where(
            Order.created_at >= day_ago, Order.status != "cancelled")).one()
        late = s.scalar(select(func.count()).where(Order.status.in_(["paid", "picking", "packed"]),
                                                   Order.created_at < now - timedelta(hours=LATE_AFTER_HOURS)))
        low = s.scalar(select(func.count()).select_from(Stock).where(Stock.on_hand - Stock.reserved <= Stock.reorder_level))
        refunds = s.scalar(select(func.count()).select_from(Refund).where(Refund.status == "pending"))
    return {"orders_24h": orders_24h, "value_24h_paise": value_24h, "late_orders": late, "low_stock_items": low,
            "pending_refunds": refunds, "by_status": by_status, "as_of": now}


@router.get("/events")
def recent_events(db: Db, _: Me, limit: int = 30) -> list[EventOut]:
    with db.read() as s:
        rows = s.scalars(select(Event).order_by(Event.id.desc()).limit(min(limit, 200))).all()
        return [EventOut.model_validate(e, from_attributes=True) for e in rows]
