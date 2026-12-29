"""For machines, not people: load balancers, Kubernetes and Prometheus. Served outside /api so it is never made public."""
from __future__ import annotations

import contextlib

from fastapi import APIRouter, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from .. import observability as obs
from .deps import Db

router = APIRouter(include_in_schema=False)


@router.get("/healthz")
def alive() -> dict:
    """Is the process running? Nothing else is checked: a slow database must not make Kubernetes kill healthy servers."""
    return {"status": "alive"}


@router.get("/readyz")
def ready(db: Db, response: Response) -> dict:
    """Can this server do useful work right now? If not, the load balancer should send traffic elsewhere for a while."""
    try:
        with db.read() as s:
            s.execute(select(1))
        return {"status": "ready"}
    except Exception:
        response.status_code = 503
        return {"status": "database unavailable"}


@router.get("/metrics")
def metrics(request: Request) -> Response:
    with contextlib.suppress(OperationalError):      # when the database is away we need the other numbers more than ever
        waiting, age = request.app.state.relay.waiting()
        obs.EVENTS_WAITING.set(waiting)
        obs.EVENTS_AGE.set(age)
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
