# The web service on port 8200. The dashboard from Module 4 finds it by itself.
# (No "from __future__ import annotations" here: FastAPI needs the real types.)
import time
from collections import defaultdict, deque
from typing import Annotated, Literal

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .auth import Person, read_token
from .refunds import NotAllowed
from .service import Agent

SHOWN = ("id", "order_id", "amount_paise", "reason", "evidence", "policy", "requested_at", "asked_by", "approver")


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    thread_id: str | None = Field(default=None, max_length=80)


class DecisionIn(BaseModel):
    decision: Literal["approve", "reject"]


def create_app(agent: Agent) -> FastAPI:
    app = FastAPI(title="Meridian agent")
    recent: dict[str, deque] = defaultdict(deque)

    def who(authorization: Annotated[str, Header()] = "") -> Person:
        try:
            return read_token(authorization.removeprefix("Bearer "), agent.settings.jwt_secret)
        except (jwt.InvalidTokenError, KeyError):
            raise HTTPException(401, "Please log in again.") from None

    Me = Annotated[Person, Depends(who)]

    @app.exception_handler(NotAllowed)
    def not_allowed(request, err: NotAllowed):
        return JSONResponse({"detail": err.detail}, err.status)

    @app.get("/agent/health")
    def health():
        return {"status": "ok", "brain": agent.brain.name}

    @app.post("/agent/chat")
    def chat(body: ChatIn, me: Me):
        times, now = recent[me.name], time.monotonic()
        while times and now - times[0] > 60:
            times.popleft()
        if len(times) >= agent.settings.messages_per_minute:
            raise HTTPException(429, "Too many messages. Please wait a minute.", headers={"Retry-After": "60"})
        times.append(now)
        return agent.chat(me, body.message, body.thread_id)

    @app.get("/agent/approvals")
    def approvals(me: Me):
        if me.role not in ("support", "manager"):
            return []
        return [{k: r[k] for k in SHOWN} for r in agent.refunds.waiting()]

    @app.post("/agent/approvals/{request_id}")
    def decide(request_id: str, body: DecisionIn, me: Me):
        done = agent.refunds.decide(me, request_id, body.decision)
        return {"id": request_id, "status": done["status"], "result": done.get("result", "")}

    @app.get("/agent/audit/{order_id}")
    def audit(order_id: int, me: Me):
        if me.role != "manager":
            raise HTTPException(403, "Only a manager can read the audit log.")
        return agent.store.story(order_id)

    return app
