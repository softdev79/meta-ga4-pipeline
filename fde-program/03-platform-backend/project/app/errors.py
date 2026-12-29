"""One way to say "no". Every error the API returns on purpose has a stable `code` that programs can rely on."""
from __future__ import annotations

import logging

from fastapi import Request
from fastapi.responses import JSONResponse

log = logging.getLogger("meridian")


class Problem(Exception):
    def __init__(self, status: int, code: str, detail: str, /, **extra):  # the "/" lets extra contain "status" too
        super().__init__(detail)
        self.status, self.code, self.detail, self.extra = status, code, detail, extra


def to_response(request: Request, problem: Problem) -> JSONResponse:
    body = {"code": problem.code, "detail": problem.detail, **problem.extra}
    headers = {"Retry-After": str(problem.extra["retry_after"])} if "retry_after" in problem.extra else None
    return JSONResponse(body, problem.status, headers, media_type="application/problem+json")


def database_away(request: Request, error: Exception) -> JSONResponse:
    """Not our bug and not the bug of the caller: "later" is the honest answer. Every write has an Idempotency-Key, so trying again is safe."""
    log.error("database is away: %s", type(error).__name__)
    return to_response(request, Problem(503, "database_unavailable", "We cannot reach our database right now. Please try again in a few seconds.", retry_after=3))
