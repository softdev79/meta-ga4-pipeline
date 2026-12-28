"""One row per question: what was asked, what was found, what was answered, how long it took, what it cost, was it helpful.

Without this table you cannot debug a bad answer, show the value to the client, or know which policy is missing.
"""
from __future__ import annotations

import json
import sqlite3
import time
from collections import Counter
from pathlib import Path

COLUMNS = ("trace_id", "at", "username", "role", "question", "answer", "outcome", "sources", "notes", "ms", "tokens_in", "tokens_out",
           "cost_usd", "brain", "prompt_version", "index_version")


class SqliteTraces:
    def __init__(self, path: Path | str) -> None:
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute(f"CREATE TABLE IF NOT EXISTS traces ({', '.join(COLUMNS)}, helpful, PRIMARY KEY (trace_id))")

    def add(self, trace: dict) -> None:
        values = [json.dumps(trace[c]) if isinstance(trace[c], list | dict) else trace[c] for c in COLUMNS]
        self.db.execute(f"INSERT INTO traces ({', '.join(COLUMNS)}) VALUES ({', '.join('?' * len(COLUMNS))})", values)

    def rate(self, trace_id: str, username: str, helpful: bool) -> bool:
        """Only the person who asked can rate the answer."""
        done = self.db.execute("UPDATE traces SET helpful = ? WHERE trace_id = ? AND username = ?", (int(helpful), trace_id, username))
        return done.rowcount == 1

    def rows(self, days: float = 7) -> list[sqlite3.Row]:
        return self.db.execute("SELECT * FROM traces WHERE at >= ? ORDER BY at", (time.time() - days * 86_400,)).fetchall()


class LogTraces:
    """On AWS Lambda there is no disk to keep. One JSON line in the log is enough: CloudWatch Logs Insights can search it."""

    def add(self, trace: dict) -> None:
        print(json.dumps({"kind": "trace", **trace}))

    def rate(self, trace_id: str, username: str, helpful: bool) -> bool:
        print(json.dumps({"kind": "feedback", "trace_id": trace_id, "username": username, "helpful": helpful}))
        return True


def review(rows: list) -> str:
    """The weekly page for Sofia (support), Priya (sponsor) and your own product team."""
    if not rows:
        return "No questions in this period."
    total, outcomes = len(rows), Counter(r["outcome"] for r in rows)
    times = sorted(sum(json.loads(r["ms"]).values()) for r in rows)
    rated = [r["helpful"] for r in rows if r["helpful"] is not None]
    lines = [f"# Copilot review: {total} questions", "",
             f"- Answered with a source: {outcomes['answered'] + outcomes['fallback']} ({(outcomes['answered'] + outcomes['fallback']) / total:.0%})",
             f"- Said \"I do not know\": {outcomes['not_covered']}", f"- Blocked: {outcomes['blocked']}",
             f"- Marked helpful: {sum(rated)} of {len(rated)} ratings",
             f"- Time: half of all answers within {times[total // 2]:.0f} ms, 95% within {times[min(total - 1, int(total * 0.95))]:.0f} ms",
             f"- Cost: ${sum(r['cost_usd'] for r in rows):.4f} in total, ${sum(r['cost_usd'] for r in rows) / total * 1000:.4f} for 1,000 questions"]
    if bad := [r for r in rows if r["helpful"] == 0]:
        lines += ["", "## Not helpful: read these first"] + [f"- {r['question']} -> {r['answer']}" for r in bad]
    if gaps := Counter(r["question"] for r in rows if r["outcome"] == "not_covered"):
        lines += ["", "## Not in any policy: ask the policy owners"] + [f"- {q} ({n}x)" for q, n in gaps.most_common(10)]
    return "\n".join(lines)
