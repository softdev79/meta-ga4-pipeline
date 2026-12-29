"""Puts the pieces together. Run it with:  uvicorn app.main:app --reload"""
from __future__ import annotations

import asyncio
import contextlib
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import OperationalError

from . import observability, realtime
from .api import auth, health, ops, orders, payments, stock
from .cache import Cache
from .config import Settings
from .db import Database
from .errors import Problem, database_away, to_response
from .events import DirectBus, Relay, SqsBus

log = logging.getLogger("meridian")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    observability.setup_logging(settings.log_level)
    db = Database(settings.database_url)
    hub = realtime.Hub()
    bus = SqsBus(settings.event_queue_url) if settings.event_queue_url else DirectBus(db)
    relay = Relay(db, bus, hub, settings.relay_seconds)

    async def work() -> None:
        """The database may be away when we start. We stay, answer "not ready" and try again every second.
        A program that gives up instead is started again by Kubernetes, but later and later (10, 20, 40 ... seconds)."""
        while True:
            try:
                await asyncio.to_thread(db.create_tables)
                break
            except OperationalError:
                log.warning("the database is away, next try in one second")
                await asyncio.sleep(1)
        await relay.run_forever()

    @contextlib.asynccontextmanager
    async def lifespan(app: FastAPI):
        with contextlib.suppress(OperationalError):      # normally the tables are there before the first visitor comes
            db.create_tables()
        task = asyncio.create_task(work())
        yield
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await task
        db.engine.dispose()

    app = FastAPI(title="Meridian Platform API", version="1.0", lifespan=lifespan)
    app.state.settings, app.state.db, app.state.hub, app.state.relay = settings, db, hub, relay
    app.state.cache = Cache(settings.cache_url)
    app.add_exception_handler(Problem, to_response)
    app.add_exception_handler(OperationalError, database_away)
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["GET", "POST"],
                       allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"],
                       expose_headers=["X-Request-ID", "Idempotent-Replay"])
    app.add_middleware(observability.AccessLog)  # added last, so it is the outermost layer and sees everything
    app.include_router(health.router)
    for module in (auth, orders, payments, stock, ops, realtime):
        app.include_router(module.router, prefix="/api")
    if settings.dashboard_dir:  # Module 4 builds the dashboard into static files; then one server can do both jobs
        app.mount("/", StaticFiles(directory=settings.dashboard_dir, html=True), name="dashboard")
    return app


app = create_app()
