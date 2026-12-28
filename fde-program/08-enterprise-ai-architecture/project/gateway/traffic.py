"""Traffic for practice: people who ask the exam questions again and again, popular ones more often."""
from __future__ import annotations

import random
import threading
import time
from collections import Counter

from .core import Gateway, Refused
from .exam import exam
from .providers import Pretend


def play(gateway: Gateway, seconds: float = 15, per_second: float = 20, broken: str | None = None, only: str | None = None, seed: int = 1) -> Counter:
    """A model that you name in `broken` fails during the middle third of the time."""
    rng, questions, seen, threads = random.Random(seed), exam(), Counter(), []
    weights = [1 / n for n in range(1, len(questions) + 1)]

    def ask(feature: str, question: str, person: int) -> None:
        body = {"messages": [{"role": "user", "content": [{"text": question}]}], "requestMetadata": {"conversation": f"person-{person}"}}
        try:
            _, facts = gateway.converse(feature, body)
            seen["cached" if facts["cached"] else "rescued by plan B" if facts["tried"] else "answered"] += 1
        except Refused as err:
            seen[err.kind] += 1

    start, due = time.monotonic(), 0.0
    while due < seconds:
        due += rng.expovariate(per_second)
        time.sleep(max(0, start + due - time.monotonic()))
        if broken:
            Pretend.broken = {broken} if seconds / 3 < due < 2 * seconds / 3 else set()
        feature = only or rng.choices(["copilot", "agent", "summaries"], [70, 20, 10])[0]
        threads.append(threading.Thread(target=ask, args=(feature, rng.choices(questions, weights)[0]["question"], rng.randint(1, 400))))
        threads[-1].start()
    for t in threads:
        t.join()
    Pretend.broken = set()
    return seen
