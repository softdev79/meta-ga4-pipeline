"""The rules of the lab. They decide what a person tells you, and what it was worth.

A language model may choose the words (speech.py), but it never decides about facts or points. So everybody plays the same game.
"""
from __future__ import annotations

import re
import tomllib
from collections import Counter
from pathlib import Path

SCENARIOS = Path(__file__).resolve().parent.parent / "scenarios"
MINUTES_PER_QUESTION = 3

START = r"^\s*(?:(?:so|and|but|ok|okay|thanks|thank you|please|hello|hi|good morning|sorry|\w+)[,.!]\s*|(?:so|and|but|please)\s+)*(?:(?:can|could|would|will) you (?:please |perhaps |maybe )?)?"
OPEN = re.compile(START + r"(?:how|what|why|when|where|who|which|whose|tell|show|describe|explain|walk|take me|give me an example|in which)\b", re.I)
PUSH = re.compile(r"\b(?:(?:we|i|you) (?:could|can|will|would|should|want to|need to) (?:build|use|add|make|create|automate|install|replace|move)\b|(?:do|would|will) you (?:want|like|need|use) (?:an?|the|our|some|to have) |what if (?:we|i|there)|how about|let's|let us)", re.I)
LEAD = re.compile(r"(?:, right\?|, correct\?|isn't it|don't you|doesn't it|wouldn't you|\bsurely\b|\bobviously\b)", re.I)
ELSE = re.compile(r"\b(?:what else|anything else|something else|did i (?:forget|miss)|forgets? to ask|(?:have|should) i (?:not )?(?:asked|ask|forgot|forgotten|missed)|who else|whom else|should i (?:talk|speak) to|(?:should|must) (?:i|we) know|nobody (?:asks|talks)|never asks?)\b", re.I)
SHOW = re.compile(r"\b(?:show me|(?:can|could|may) i (?:see|watch|look|sit|listen|come|join)|let me (?:see|watch)|an example|walk me through|take me through|last time)\b", re.I)
WIDE = re.compile(r"\b(?:problem|do you see|every day|how does (?:an?|the) [\w ]+? (?:move|work|go|run|happen|look)|normal day|typical day|your day|your (?:work|job|team|role)|hurts?|worr(?:y|ies)|keeps you awake|go(?:es)? wrong|annoy\w*|your week)\b", re.I)
JARGON = re.compile(r"\b(?:apis?|kubernetes|k8s|vector|embeddings?|rag|llm|websockets?|schemas?|latency|terraform|microservices?|idempoten\w+|webhooks?|containers?|docker|json|etl|crud|backend|frontend|middleware|tokens?|pipeline|orm|fine-tun\w+)\b", re.I)
COMMON = set("a an the of for to in on at by with from and or but is are was were be been do does did you your i we they he she it them their his her its my our us me this that these those what when where who why how which can could would will should have has had not no yes there here about some any all one please tell show many much often before may might take first get got go goes thing things".split())


def stem(word: str) -> str:
    for end, new in (("ies", "y"), ("sses", "ss"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if word.endswith(end) and len(word) - len(end) >= 3 and not word.endswith("ss"):
            word = word[: -len(end)] + new
            break
    return word.rstrip("e") or word


def words(text: str) -> set[str]:
    return {stem(w) for w in re.findall(r"[a-z0-9]+", text.lower().replace("'s", "")) if w not in COMMON}


def scenarios() -> dict[str, Path]:
    return {p.stem: p for p in sorted(SCENARIOS.glob("*.toml"))}


def load(name: str) -> dict:
    found = scenarios()
    if name not in found:
        raise SystemExit(f'There is no scenario "{name}". There are: {", ".join(found)}')
    return tomllib.loads(found[name].read_text(encoding="utf-8")) | {"name": name}


class Discovery:
    """Act 1. Every question costs time, and people answer what you ask, not what you should have asked."""

    def __init__(self, scenario: dict) -> None:
        self.people = {p["id"]: p for p in scenario["person"]}
        self.facts = {f["id"]: f | {"person": p["id"]} for p in scenario["person"] for f in p["fact"]}
        self.left = {p["id"]: p.get("minutes", 30) for p in scenario["person"]}
        self.known: list[str] = []
        self.asked: list[dict] = []          # who, question, kinds
        self.rare = {p["id"]: Counter(w for f in p["fact"] for w in words(f["ask"])) for p in scenario["person"]}

    def kinds(self, question: str) -> list[str]:
        """What kind of question is this? One question can be of several kinds."""
        kinds = ["open" if (OPEN.search(question) or SHOW.search(question) or ELSE.search(question)) and not PUSH.search(question) else "closed"]
        kinds += ["solution"] * bool(PUSH.search(question)) + ["leading"] * bool(LEAD.search(question)) + ["jargon"] * bool(JARGON.search(question))
        return kinds + ["two at once"] * (question.count("?") > 1)

    def ready(self, fact: dict) -> bool:
        return fact["id"] not in self.known and all(f in self.known for f in fact.get("after", []))

    def best(self, who: str, question: str) -> dict | None:
        """The fact that fits best. A word that fits only one fact counts more than a word that fits all of them."""
        asked, rare = words(question.split("?")[0]), self.rare[who]
        rated = [(sum(1 / rare[w] for w in words(f["ask"]) & asked), f) for f in self.people[who]["fact"]]
        good = [(score + 0.1 * self.ready(f) - 0.3 * bool(f.get("show")), f) for score, f in rated if score >= 0.5]
        return max(good, key=lambda x: x[0])[1] if good else None

    def ask(self, who: str, question: str) -> tuple[str, str | None]:
        """-> what the person says, and the id of the fact if there was a new one"""
        person, kinds = self.people[who], self.kinds(question)
        if self.left[who] <= 0:
            return f"{person['name']} has left for the next meeting.", None
        self.left[who] -= MINUTES_PER_QUESTION
        self.asked.append({"who": who, "question": question, "kinds": kinds})
        waiting = [f for f in person["fact"] if self.ready(f)]
        fact = None
        if "solution" in kinds:
            return person.get("polite", "Sure, that sounds nice. You are the expert."), None
        if ELSE.search(question):
            fact = next((f for f in waiting if f.get("hidden")), None)
            if not fact:
                return person.get("nothing_else", "No, I think that was everything from my side."), None
        if not fact and SHOW.search(question):               # whoever wants to see the work, sees what nobody would have told
            fact = next((f for f in waiting if f.get("show")), None)
        fact = fact or self.best(who, question)
        if not fact and (WIDE.search(question) or not words(question)) and "open" in kinds:
            fact = next((f for f in waiting if not f.get("hidden") and not f.get("show")), None)
        if not fact:
            return person["lost"], None
        if fact["id"] in self.known:
            return f"As I said: {fact['text']}", None
        if not self.ready(fact):
            return fact.get("not_yet", "Hm. That is a longer story."), None
        if fact.get("show") and not SHOW.search(question):
            return fact.get("short", "It is easier to show than to explain."), None
        if "closed" in kinds:
            return fact.get("short", "Yes, more or less."), None
        self.known.append(fact["id"])
        return fact["text"], fact["id"]

    def quality(self) -> dict[str, int]:
        return Counter(k for a in self.asked for k in a["kinds"])

    def points(self) -> tuple[int, int]:
        """-> points for the facts (25), points for the way of asking (8)"""
        found, all_of_them = (sum(self.facts[f].get("weight", 1) for f in ids) for ids in (self.known, self.facts))
        q, n = self.quality(), max(len(self.asked), 1)
        way = 8 * (q["open"] / n) - 2 * q["solution"] - q["leading"] - q["two at once"] - q["jargon"]
        return round(25 * min(1, found / all_of_them / 0.8)), max(0, round(way)) if len(self.asked) >= 5 else 0


def judge(answer: str, rules: dict) -> tuple[list[str], list[str]]:
    """-> what is missing in a written answer, and what should not have been said. The rules are patterns in the scenario."""
    missing = [label for label, pattern in rules.get("must", []) if not re.search(pattern, answer, re.I)]
    wrong = [label for label, pattern in rules.get("avoid", []) if re.search(pattern, answer, re.I)]
    return missing, wrong


def close_enough(given: str, right: float, tolerance: float) -> bool:
    found = re.search(r"-?\d+(?:\.\d+)?", given.replace(",", ""))
    return bool(found) and abs(float(found[0]) - right) <= tolerance
