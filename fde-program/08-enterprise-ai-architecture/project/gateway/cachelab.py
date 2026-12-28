"""A tempting idea: when a new question is *similar* to an old one, give the old answer again ("semantic cache").

This lab measures what that costs. 30 pairs mean the same, 30 pairs only look the same.
"""
from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

from .providers import embed

FILE = Path(__file__).resolve().parent.parent / "evals" / "pairs.jsonl"


def from_ollama(text: str) -> list[float]:
    """Real embeddings from a small model on your own computer."""
    ask = urllib.request.Request(os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/embed", json.dumps({"model": "nomic-embed-text", "input": text}).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(ask, timeout=60) as reply:
        vector = json.loads(reply.read())["embeddings"][0]
    length = sum(x * x for x in vector) ** 0.5
    return [x / length for x in vector]


def results(embedder=embed) -> list[tuple[float, bool, str, str]]:
    out = []
    for line in FILE.read_text(encoding="utf-8").splitlines():
        a, b, same = json.loads(line)
        x, y = embedder(a), embedder(b)
        out.append((sum(p * q for p, q in zip(x, y)), same, a, b))
    return sorted(out, reverse=True)


def table(rows) -> str:
    lines = ["similar enough from   saved calls   wrong answers", "-" * 50]
    same, other = sum(r[1] for r in rows), sum(not r[1] for r in rows)
    for limit in (0.95, 0.9, 0.85, 0.8, 0.7, 0.6, 0.5):
        good, bad = (sum(r[0] >= limit and r[1] is want for r in rows) for want in (True, False))
        lines.append(f"{limit:<22.2f}{good:>3} of {same}{bad:>12} of {other}")
    worst = next(r for r in rows if not r[1])
    return "\n".join([*lines, "", f"The most dangerous pair, similarity {worst[0]:.2f}:", f"  {worst[2]}", f"  {worst[3]}"])
