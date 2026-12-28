"""Retry things that can heal by themselves. Fail fast on things that cannot."""
from __future__ import annotations

import logging
import random
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")
log = logging.getLogger("meridian_ingest")


class TransientError(Exception):
    """A dropped connection, a timeout, a busy server. Worth another try."""


def with_retries(action: Callable[[], T], *, attempts: int = 5, base: float = 0.5, cap: float = 20.0,
                 sleep: Callable[[float], None] = time.sleep, rng: random.Random | None = None) -> T:
    """Exponential backoff with full jitter.

    Waits grow (0.5s, 1s, 2s, 4s ...) so a struggling server can recover. The random part stops
    a hundred clients from all coming back at the same instant and knocking it over again.
    """
    rng = rng or random.Random()
    for attempt in range(1, attempts + 1):
        try:
            return action()
        except TransientError as err:
            if attempt == attempts:
                raise
            wait = rng.uniform(0, min(cap, base * 2 ** (attempt - 1)))
            log.warning("transient failure, will retry", extra={"attempt": attempt, "wait_s": round(wait, 2), "error": str(err)})
            sleep(wait)
    raise AssertionError("unreachable")
