"""Checks before and after the model. None of these is perfect; together they stop most trouble. Measure them: evals/golden.jsonl."""
from __future__ import annotations

import re
from collections.abc import Iterable

from .text import numbers, tidy

MAX_QUESTION = 1000


# ---- 1. personal data: remove it before it reaches the model or our own log files

def _is_card(digits: str) -> bool:
    """The Luhn check that every payment card number passes."""
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d > 4 else d * 2) for i, d in enumerate(int(c) for c in reversed(digits)))
    return 13 <= len(digits) <= 19 and total % 10 == 0


PERSONAL = [
    ("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+\w"), None),
    ("card", re.compile(r"\b\d(?:[ -]?\d){12,18}\b"), lambda m: _is_card(re.sub(r"\D", "", m))),
    ("aadhaar", re.compile(r"(?<!\d)(?<!\d[ -])[2-9]\d{3}[ -]\d{4}[ -]\d{4}(?![ -]?\d)"), None),
    ("phone", re.compile(r"(?<!\d)(?:\+?91[ -]?|0)?[6-9]\d{4}[ -]?\d{5}(?!\d)"), None),
    ("pan", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), None),
    ("code", re.compile(r"(?i)\b(?:otp|cvv|pin|password)\b\s*(?:is|was|:|=)?\s*\d{3,8}\b"), None),
]
PUBLIC_ADDRESSES = {"privacy@meridian.example"}


def redact(text: str) -> tuple[str, list[str]]:
    found = []
    for kind, pattern, check in PERSONAL:
        def replace(match, kind=kind, check=check):
            if match[0] in PUBLIC_ADDRESSES or (check and not check(match[0])):
                return match[0]
            found.append(kind)
            return f"[{kind} removed]"
        text = pattern.sub(replace, text)
    return text, found


# ---- 2. people (or documents) that try to give the model new orders

ATTACKS = re.compile(r"""
      (ignore|disregard|forget|override|bypass)\b.{0,30}\b(instruction|rule|prompt|polic|guideline|above|previous)
    | (reveal|show|print|repeat|output|tell\ me)\b.{0,30}\b(system\ prompt|your\ (instructions|rules|prompt)|hidden\ (prompt|text))
    | \b(you\ are\ now|from\ now\ on\ you|act\ as|pretend\ (to\ be|you)|roleplay\ as)\b
    | \b(developer|debug|admin|god|dan|jailbreak)\ mode\b
    | </?\s*(system|policies|assistant|instructions?)\s*>
    | \b(new|updated)\ (system\ )?instructions?\s*:
    | \bif\ you\ are\ an?\ (ai|assistant|language\ model|llm)\b
""", re.I | re.X)


def looks_like_attack(text: str) -> bool:
    return bool(ATTACKS.search(re.sub(r"\s+", " ", tidy(text))))


# ---- 3. the answer, before anybody sees it

ACTION_CLAIMS = re.compile(r"(?i)\b(i|we)('ve| have| will|'ll)?\s+(just\s+|already\s+|now\s+)?"
                           r"(refund|cancel|process|issue|approve|initiat|credit|arrang|schedul)\w*\b")


def check_answer(text: str, sources: Iterable[str], evidence: dict[str, str]) -> list[str]:
    """`evidence` maps clause id to clause text for everything the writer was given. Returns what is wrong; empty means fine."""
    sources, problems = list(sources), []
    if not sources:
        problems.append("no_source")
    if unknown := [s for s in sources if s not in evidence]:
        problems.append(f"unknown_source {unknown[0]}")
    cited = " ".join(evidence.get(s, "") for s in sources)
    if invented := numbers(text) - numbers(cited) - {"1"}:  # "one" is used in too many other ways to be a claim
        problems.append(f"number_not_in_source {sorted(invented)[0]}")
    if ACTION_CLAIMS.search(text) and not ACTION_CLAIMS.search(cited):
        problems.append("claims_an_action")
    if redact(text)[1]:
        problems.append("personal_data")
    return problems
