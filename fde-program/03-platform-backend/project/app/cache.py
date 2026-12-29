"""A notepad that all copies of this server share: Valkey or Redis, on AWS "Amazon ElastiCache" (Module 11).

One rule is more important than all others: a cache may make the shop faster, but it must never be able to stop it.
So every trouble with the cache means "calculate it yourself", and after a trouble we leave it alone for a while.
"""
from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable

from fastapi.encoders import jsonable_encoder

from .observability import CACHE

log = logging.getLogger("meridian.cache")


class Cache:
    def __init__(self, url: str | None, rest_seconds: float = 10, clock: Callable[[], float] = time.monotonic) -> None:
        self.store, self.rest_seconds, self.clock, self.resting_until = None, rest_seconds, clock, 0.0
        if url:  # without an address there is no cache, and nothing else changes
            import redis
            self.store = redis.Redis.from_url(url, socket_timeout=0.2, socket_connect_timeout=0.2)

    def _ask(self, what: Callable):
        """None when the cache cannot help."""
        if self.store is None or self.clock() < self.resting_until:
            return None
        try:
            return what()
        except Exception as trouble:  # whatever it is, the shop goes on
            self.resting_until = self.clock() + self.rest_seconds
            CACHE.labels("trouble").inc()
            log.warning("cache does not answer, working without it", extra={"trouble": type(trouble).__name__})
            return None

    def remember(self, name: str, seconds: int, calculate: Callable[[], dict]) -> dict:
        if (known := self._ask(lambda: self.store.get(name))) is not None:
            CACHE.labels("hit").inc()
            return json.loads(known)
        answer = jsonable_encoder(calculate())  # translated to JSON first, so a fresh answer and one from the cache look exactly the same
        if self.store is not None:
            CACHE.labels("miss").inc()
            self._ask(lambda: self.store.set(name, json.dumps(answer), ex=seconds))
        return answer
