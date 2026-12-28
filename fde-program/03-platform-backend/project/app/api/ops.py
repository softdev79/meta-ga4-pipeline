from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy import func, select

from .. import observability as obs
from ..db import utcnow
from ..models import Event, Order, Refund, Stock
from ..schemas import EventOut
from ..security import Me
from .deps import Db

router = APIRouter(tags=["operations"])
LATE_AFTER_HOURS = 24


@router.get("/ops/kpis")
def kpis(db: Db, _: Me) -> dict:
    """The numbers Arjun asks for every morning, in one call."""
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


@router.get("/ops/events")
def recent_events(db: Db, _: Me, limit: int = 30) -> list[EventOut]:
    with db.read() as s:
        rows = s.scalars(select(Event).order_by(Event.id.desc()).limit(min(limit, 200))).all()
        return [EventOut.model_validate(e, from_attributes=True) for e in rows]


@router.get("/healthz", include_in_schema=False)
def alive() -> dict:
    """Is the process running? Nothing else is checked: a slow database must not make Kubernetes kill healthy servers."""
    return {"status": "alive"}


@router.get("/readyz", include_in_schema=False)
def ready(db: Db, response: Response) -> dict:
    """Can this server do useful work right now? If not, the load balancer should send traffic elsewhere for a while."""
    try:
        with db.read() as s:
            s.execute(select(1))
        return {"status": "ready"}
    except Exception:
        response.status_code = 503
        return {"status": "database unavailable"}


@router.get("/metrics", include_in_schema=False)
def metrics(request: Request) -> Response:
    waiting, age = request.app.state.relay.waiting()
    obs.EVENTS_WAITING.set(waiting)
    obs.EVENTS_AGE.set(age)
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
