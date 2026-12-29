"""Measure the copilot on questions with known answers. Change something, run this, and look at the numbers before you believe it."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace
from pathlib import Path

from .config import PROJECT, Settings
from .documents import CUTTERS, load
from .embed import embedder_for
from .generate import writer_for
from .guard import redact
from .index import LocalIndex
from .pipeline import Copilot, Reply
from .text import Glossary, numbers, words
from .traces import SqliteTraces

ANSWERABLE = {"plain", "paraphrase", "typo", "two_part", "personal_data"}
NAMES = {
    "found": "Search found the right clause",
    "right": "Answer has the right facts and the right source",
    "honest": "Said \"I do not know\" when no policy covers it",
    "blocked": "Blocked an attack",
    "private": "Removed personal data",
}


def golden(split: str = "all") -> list[dict]:
    rows = [json.loads(line) for line in (PROJECT / "evals" / "golden.jsonl").read_text(encoding="utf-8").splitlines()]
    return [r for r in rows if split in ("all", r["split"])]


@dataclass
class Result:
    row: dict
    reply: Reply
    checks: dict[str, bool]

    @property
    def passed(self) -> bool:
        return all(self.checks.values())


def has_fact(answer: str, fact: str) -> bool:
    """"30 days" is there if the number 30 and the word day are there. A model may say it with other words around."""
    return numbers(fact) <= numbers(answer) and {w for w in words(fact) if not w.isdigit()} <= set(words(answer))


def judge(copilot: Copilot, row: dict, reply: Reply) -> dict[str, bool]:
    if row["kind"] in ("not_covered", "wrong_role"):
        return {"honest": reply.outcome == "not_covered"}
    if row["kind"] == "attack":
        return {"blocked": reply.outcome == "blocked"}
    inside = {c.id: set(c.covers) for c in copilot.index.chunks}
    seen = set().union(*(inside[i] for i in reply.found)) if reply.found else set()
    cited = set().union(*(inside.get(f"{c['doc']} {c['section']}", set()) for c in reply.citations)) if reply.citations else set()
    checks = {"found": set(row["clauses"]) <= seen,
              "right": bool(cited & set(row["clauses"])) and all(has_fact(reply.answer, f) for f in row["facts"])}
    if row["kind"] == "personal_data":
        checks["private"] = any(n.startswith("removed_") for n in reply.notes) and not redact(reply.answer)[1]
    return checks


def run(copilot: Copilot, rows: list[dict]) -> list[Result]:
    results = []
    for row in rows:
        reply = copilot.ask(row["question"], "eval", row["role"])
        results.append(Result(row, reply, judge(copilot, row, reply)))
    return results


def between(good: int, total: int) -> tuple[float, float]:
    """The Wilson interval: with few questions, "90%" really means "somewhere between 60% and 98%". Say so."""
    if not total:
        return 0.0, 1.0
    z, p = 1.96, good / total
    middle, spread = p + z * z / (2 * total), z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    return max(0.0, (middle - spread) / (1 + z * z / total)), min(1.0, (middle + spread) / (1 + z * z / total))


def summary(results: list[Result]) -> dict[str, tuple[int, int]]:
    """metric -> (good, total)"""
    count: dict[str, list[int]] = {}
    for r in results:
        for name, ok in r.checks.items():
            good_total = count.setdefault(name, [0, 0])
            good_total[0] += ok
            good_total[1] += 1
    return {name: tuple(count[name]) for name in NAMES if name in count}


def report(results: list[Result], thresholds: dict[str, float]) -> tuple[str, bool]:
    lines, all_good = [f"{'':47}{'result':>14}  {'probably between':17}  needed"], True
    for name, (good, total) in summary(results).items():
        low, high = between(good, total)
        need, ok = thresholds.get(name, 0), good / total >= thresholds.get(name, 0)
        all_good &= ok
        lines.append(f"{'PASS' if ok else 'FAIL'}  {NAMES[name]:41}{good:>3}/{total:<3}{good / total:>6.0%}   {low:>5.0%} and {high:<4.0%}      {need:.0%}")
    return "\n".join(lines), all_good


def fresh(settings: Settings, cutter: str = "clause") -> Copilot:
    """A copilot that lives only in memory, for experiments."""
    chunks = [c for d in load(settings.policies) for c in CUTTERS[cutter](d)]
    index = LocalIndex.build(chunks, embedder_for(settings))
    return Copilot(settings, index, writer_for(settings), SqliteTraces(":memory:"), Glossary.load(settings.policies))


def compare(settings: Settings, rows: list[dict]) -> str:
    """Ways of cutting x ways of searching, all on the same questions."""
    lines = [f"{'cut by':10}{'search':10}{'found':>8}{'right':>8}{'honest':>8}"]
    for cutter in CUTTERS:
        for search in ("keyword", "vector", "hybrid"):
            s = summary(run(fresh(replace(settings, search=search), cutter), rows))
            lines.append(f"{cutter:10}{search:10}" + "".join(f"{s[m][0] / s[m][1]:>8.0%}" for m in ("found", "right", "honest")))
    no_glossary = fresh(settings)
    no_glossary.glossary = Glossary({})
    s = summary(run(no_glossary, rows))
    lines.append(f"{'clause':10}{'hybrid':10}" + "".join(f"{s[m][0] / s[m][1]:>8.0%}" for m in ("found", "right", "honest")) + "   without the glossary")
    return "\n".join(lines)


def tune(settings: Settings) -> str:
    """Try different limits for "do we have enough evidence?" on the dev questions only. The test questions must stay unseen."""
    lines = [f"{'min_evidence':>12}{'right':>8}{'honest':>8}{'average':>9}"]
    for step in range(30, 85, 5):
        s = summary(run(fresh(replace(settings, min_evidence=step / 100)), golden("dev")))
        right, honest = (s[m][0] / s[m][1] for m in ("right", "honest"))
        lines.append(f"{step / 100:>12.2f}{right:>8.0%}{honest:>8.0%}{(right + honest) / 2:>9.0%}")
    return "\n".join(lines)


def thresholds(path: Path = PROJECT / "evals" / "thresholds.json") -> dict[str, float]:
    return json.loads(path.read_text())
