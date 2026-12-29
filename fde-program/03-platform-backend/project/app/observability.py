"""Logs, metrics and request ids: how you answer "what happened to order 112233?" without guessing."""
from __future__ import annotations

import json
import logging
import re
import sys
import time
import uuid
from contextvars import ContextVar
from datetime import UTC, datetime

from prometheus_client import Counter, Gauge, Histogram

request_id: ContextVar[str | None] = ContextVar("request_id", default=None)
log = logging.getLogger("meridian")

REQUESTS = Counter("http_requests_total", "Requests answered", ["method", "route", "status"])
SECONDS = Histogram("http_request_seconds", "Time to answer", ["method", "route"],
                    buckets=(.005, .01, .025, .05, .1, .25, .5, 1, 2.5, 5))
ORDERS = Counter("orders_placed_total", "Orders placed", ["warehouse"])
REFUSED = Counter("orders_refused_total", "Orders refused", ["code"])
EVENTS_WAITING = Gauge("outbox_events_waiting", "Events saved but not delivered yet")
EVENTS_AGE = Gauge("outbox_oldest_event_seconds", "Age of the oldest undelivered event")
CACHE = Counter("cache_answers_total", "What the shared cache did", ["result"])
DASHBOARDS = Gauge("live_connections", "Open WebSocket connections")

STANDARD = set(vars(logging.makeLogRecord({}))) | {"message", "asctime", "color_message"}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {"ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
                 "level": record.levelname, "msg": record.getMessage(), "request_id": request_id.get()}
        entry |= {k: v for k, v in vars(record).items() if k not in STANDARD}
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, default=str)


def setup_logging(level: str) -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    log.handlers[:] = [handler]
    log.setLevel(level)
    log.propagate = False


def route_pattern(scope) -> str:
    """"/api/orders/{order_id}", not "/api/orders/112233": one metric per order would drown Prometheus."""
    route = getattr(scope.get("route"), "path", None)
    if route is None:
        return "unmatched"
    real, pattern = scope["path"].split("/"), route.split("/")
    prefix = real[:len(real) - len(pattern) + 1]  # a route may only know its own part, without the "/api" in front
    return "/".join(prefix + pattern[1:])


class AccessLog:
    """Wraps every HTTP request: gives it an id, times it, counts it, writes one log line."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        given = dict(scope["headers"]).get(b"x-request-id", b"").decode("latin-1")
        rid = given if re.fullmatch(r"[\w-]{8,64}", given) else uuid.uuid4().hex  # never trust it blindly: it goes into logs
        token = request_id.set(rid)
        started, status = time.perf_counter(), 500

        async def send_with_id(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                message.setdefault("headers", []).append((b"x-request-id", rid.encode()))
            await send(message)

        try:
            await self.app(scope, receive, send_with_id)
        finally:
            took = time.perf_counter() - started
            route = route_pattern(scope)
            if route not in ("/healthz", "/readyz", "/metrics"):
                REQUESTS.labels(scope["method"], route, status).inc()
                SECONDS.labels(scope["method"], route).observe(took)
                log.log(logging.ERROR if status >= 500 else logging.INFO, "request", extra={
                    "method": scope["method"], "path": scope["path"], "route": route, "status": status,
                    "ms": round(took * 1000, 1), "user": scope.get("state", {}).get("username")})
            request_id.reset(token)
