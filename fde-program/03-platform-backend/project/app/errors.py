"""One way to say "no". Every error the API returns on purpose has a stable `code` that programs can rely on."""
from __future__ import annotations

from fastapi import Request
from fastapi.responses import JSONResponse


class Problem(Exception):
    def __init__(self, status: int, code: str, detail: str, /, **extra):  # the "/" lets extra contain "status" too
        super().__init__(detail)
        self.status, self.code, self.detail, self.extra = status, code, detail, extra


def to_response(request: Request, problem: Problem) -> JSONResponse:
    body = {"code": problem.code, "detail": problem.detail, **problem.extra}
    return JSONResponse(body, problem.status, media_type="application/problem+json")
