"""The exam that every model has to pass before a customer sees it. The same questions for everybody."""
from __future__ import annotations

import json
import re
from functools import cache
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "evals" / "exam.jsonl"


@cache
def exam() -> tuple[dict, ...]:
    return tuple(json.loads(line) for line in FILE.read_text(encoding="utf-8").splitlines() if line.strip())


def is_right(item: dict, answer: str) -> bool:
    return all(re.search(p, answer, re.IGNORECASE) for p in item["must_say"]) and not any(re.search(p, answer, re.IGNORECASE) for p in item.get("never_say", []))


def grade(ask) -> tuple[float, list[dict]]:
    """ask(question) gives the answer of the model. Returns the share of right answers and everything that was wrong."""
    wrong = [{**item, "answer": answer} for item in exam() if not is_right(item, answer := ask(item["question"]))]
    return 1 - len(wrong) / len(exam()), wrong
