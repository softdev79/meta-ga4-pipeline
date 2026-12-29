import random

import pytest

from meridian_ingest.retry import TransientError, with_retries


def flaky(failures: int):
    state = {"calls": 0}

    def action():
        state["calls"] += 1
        if state["calls"] <= failures:
            raise TransientError("connection reset")
        return "ok"
    return action, state


def test_heals_after_two_failures():
    waits = []
    action, state = flaky(2)
    assert with_retries(action, sleep=waits.append) == "ok"
    assert state["calls"] == 3 and len(waits) == 2


def test_gives_up_and_raises_the_real_error():
    action, state = flaky(99)
    with pytest.raises(TransientError):
        with_retries(action, attempts=4, sleep=lambda _: None)
    assert state["calls"] == 4


def test_a_bug_is_not_retried():
    calls = []

    def broken():
        calls.append(1)
        raise KeyError("typo")
    with pytest.raises(KeyError):
        with_retries(broken, sleep=lambda _: None)
    assert len(calls) == 1


def test_waits_grow_but_never_pass_the_cap():
    waits = []
    action, _ = flaky(9)
    with_retries(action, attempts=10, base=1, cap=8, sleep=waits.append, rng=random.Random(1))
    limits = [1, 2, 4, 8, 8, 8, 8, 8, 8]
    assert all(0 <= wait <= limit for wait, limit in zip(waits, limits))
    assert len(set(waits)) == len(waits), "jitter should make every wait different"
