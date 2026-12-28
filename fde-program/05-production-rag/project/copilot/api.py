"""The web service that the dashboard's Copilot page talks to.   uvicorn copilot.api:app --port 8100"""
# No "from __future__ import annotations" here: it turns type hints into text, and FastAPI could then not find `Me` below.
import time
from collections import defaultdict, deque
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

from .auth import read_token
from .pipeline import Copilot, create


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=5000)


class Rating(BaseModel):
    trace_id: str
    helpful: bool


class Limit:
    """At most N questions per person and minute. Without it, one loop in a script can empty the AI budget."""

    def __init__(self, per_minute: int) -> None:
        self.per_minute, self.seen = per_minute, defaultdict(deque)

    def check(self, name: str) -> None:
        now, recent = time.monotonic(), self.seen[name]
        while recent and recent[0] < now - 60:
            recent.popleft()
        if len(recent) >= self.per_minute:
            raise HTTPException(429, "Too many questions. Please wait a minute.", {"Retry-After": "60"})
        recent.append(now)


def create_app(copilot: Copilot | None = None) -> FastAPI:
    app = FastAPI(title="Meridian Copilot", version="1.0")
    app.state.copilot = copilot or create()
    limit = Limit(app.state.copilot.settings.questions_per_minute)

    def person(request: Request, authorization: Annotated[str, Header()] = "") -> dict:
        try:
            return read_token(authorization.removeprefix("Bearer "), request.app.state.copilot.settings.jwt_secret)
        except jwt.InvalidTokenError:
            raise HTTPException(401, "Please log in again.") from None

    Me = Annotated[dict, Depends(person)]

    @app.get("/copilot/health")
    def health() -> dict:
        c = app.state.copilot
        return {"status": "ok", "brain": c.writer.name, "clauses": len(c.index.chunks), "index_version": c.index.version}

    @app.post("/copilot/ask")
    def ask(body: Question, me: Me) -> dict:
        limit.check(me["sub"])
        reply = app.state.copilot.ask(body.question, me["sub"], me["role"])
        return {"answer": reply.answer, "outcome": reply.outcome, "citations": reply.citations, "trace_id": reply.trace_id}

    @app.post("/copilot/feedback")
    def feedback(body: Rating, me: Me) -> dict:
        if not app.state.copilot.traces.rate(body.trace_id, me["sub"], body.helpful):
            raise HTTPException(404, "Unknown answer.")
        return {"thanks": True}

    return app


def __getattr__(name: str):  # builds the app only when uvicorn asks for it, not when a test imports this file
    if name == "app":
        return create_app()
    raise AttributeError(name)
