"""One careful way to call another company's system. Every partner gets its own Caller.

Four protections, in this order: a time limit, retries with a random pause, a circuit breaker, and clear errors.
"""
from __future__ import annotations

import random
import time

import httpx2


class PartnerDown(Exception):
    """The other system does not answer. Trying later can help."""


class PartnerSaidNo(Exception):
    """The other system answered, and the answer is no (404, 403, 422 ...). Trying again would not change that."""

    def __init__(self, partner: str, status: int, detail: str) -> None:
        super().__init__(f"{partner} answered {status}: {detail}")
        self.status, self.detail = status, detail


class Breaker:
    """After 5 failures in a row, stop calling for 30 seconds. That gives the partner air, and our users a fast answer."""

    def __init__(self, limit: int = 5, pause: float = 30, clock=time.monotonic) -> None:
        self.limit, self.pause, self.clock = limit, pause, clock
        self.failures, self.opened_at = 0, None

    def allows(self) -> bool:
        return self.opened_at is None or self.clock() - self.opened_at >= self.pause  # after the pause, one call may try

    def worked(self) -> None:
        self.failures, self.opened_at = 0, None

    def failed(self) -> None:
        self.failures += 1
        if self.failures >= self.limit:
            self.opened_at = self.clock()


class Caller:
    def __init__(self, name: str, url: str = "", http=None, tries: int = 3, breaker: Breaker | None = None, sleep=time.sleep) -> None:
        self.name, self.tries, self.sleep = name, tries, sleep
        self.breaker = breaker or Breaker()
        self.http = http or httpx2.Client(base_url=url, timeout=httpx2.Timeout(10, connect=3))

    def get(self, path: str, params: dict | None = None, headers: dict | None = None) -> dict:
        return self._call("GET", path, True, params=params, headers=headers)

    def post(self, path: str, body: dict, headers: dict | None = None, repeatable: bool = False) -> dict:
        """repeatable=True promises: sending this twice has the same effect as sending it once. Only then may we retry."""
        return self._call("POST", path, repeatable, json=body, headers=headers)

    def _call(self, method: str, path: str, repeatable: bool, **request) -> dict:
        problem = "is resting after many failures"
        for attempt in range(1, self.tries + 1 if repeatable else 2):
            if not self.breaker.allows():
                raise PartnerDown(f"{self.name} {problem}")
            wait = random.uniform(0, 0.2 * 2**attempt)  # random, so that many clients do not all come back in the same moment
            try:
                answer = self.http.request(method, path, **request)
            except httpx2.TransportError as err:  # no connection, or no answer within the time limit
                problem = f"does not answer ({type(err).__name__})"
            else:
                if answer.status_code < 400:
                    self.breaker.worked()
                    return answer.json()
                if answer.status_code < 500 and answer.status_code != 429:
                    self.breaker.worked()  # it said no, but it is alive
                    raise PartnerSaidNo(self.name, answer.status_code, self._detail(answer))
                problem = f"answered {answer.status_code}"
                wait = max(wait, min(float(answer.headers.get("Retry-After", 0)), 5))
            self.breaker.failed()
            if attempt < self.tries and repeatable:
                self.sleep(wait)
        raise PartnerDown(f"{self.name} {problem}")

    @staticmethod
    def _detail(answer) -> str:
        try:
            body = answer.json()
            return str(body.get("detail") or body.get("error") or body)[:300]
        except (ValueError, AttributeError):
            return answer.text[:300]
