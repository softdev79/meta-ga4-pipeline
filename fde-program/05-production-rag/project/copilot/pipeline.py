"""The whole path of one question. Read this file first: every other file is one step of it."""
from __future__ import annotations

import re
import time
import uuid
from dataclasses import dataclass, field, replace

from . import guard
from .config import Settings
from .documents import CUTTERS, load
from .embed import embedder_for
from .generate import PROMPT_VERSION, OfflineWriter, writer_for
from .index import Hit, LocalIndex
from .text import Glossary
from .traces import SqliteTraces

SAY = {
    "not_covered": "I could not find this in Meridian's policies. Please ask the policy owner; I have noted the question.",
    "blocked": "I can only answer questions about Meridian's policies.",
    "too_long": f"Please ask a shorter question (at most {guard.MAX_QUESTION} characters).",
}


@dataclass
class Reply:
    answer: str
    outcome: str  # answered | fallback | not_covered | blocked
    citations: list[dict] = field(default_factory=list)
    trace_id: str = ""
    found: list[str] = field(default_factory=list)  # what search returned; the tests look at this
    notes: list[str] = field(default_factory=list)


class Clock:
    def __init__(self) -> None:
        self.ms, self.last = {}, time.perf_counter()

    def lap(self, name: str) -> None:
        now = time.perf_counter()
        self.ms[name], self.last = round(self.ms.get(name, 0) + (now - self.last) * 1000, 1), now


class Copilot:
    def __init__(self, settings: Settings, index, writer, traces, glossary: Glossary) -> None:
        self.settings, self.index, self.writer, self.traces, self.glossary = settings, index, writer, traces, glossary

    def find(self, question: str, role: str) -> list[Hit]:
        """A question with two parts needs two searches: "how long, and who pays?" is one sentence but two topics."""
        question = re.sub(r"\[\w+ removed\]", " ", question)
        parts = [p for p in re.split(r"\?\s+|\band (?=how|what|when|who|where|can|do|does|is|are)\b", question) if len(p.split()) > 2][:3]
        best: dict[str, Hit] = {}
        for number, part in enumerate(parts or [question]):
            context = f" {parts[0]}" if number else ""  # "and where is it offered?" makes no sense without the first part
            for hit in self.index.search(self.glossary.translate(part + context), role, self.settings.top_k, self.settings.search):
                if hit.chunk.id not in best or hit.evidence > best[hit.chunk.id].evidence:
                    best[hit.chunk.id] = replace(hit, part=number)
        return sorted(best.values(), key=lambda h: -h.score)

    def ask(self, question: str, username: str = "you", role: str = "support") -> Reply:
        clock, notes, found, draft = Clock(), [], [], None
        safe, personal = guard.redact(guard.tidy(question).strip())
        notes += [f"removed_{kind}" for kind in personal]
        if len(question) > guard.MAX_QUESTION:
            reply = Reply(SAY["too_long"], "blocked")
        elif guard.looks_like_attack(safe):
            reply = Reply(SAY["blocked"], "blocked")
        else:
            clock.lap("check")
            hits = self.find(safe, role)
            found = [h.chunk.id for h in hits]
            clock.lap("search")
            enough = bool(hits) and max(h.evidence for h in hits) >= self.settings.evidence_needed
            if not enough:
                reply = Reply(SAY["not_covered"], "not_covered")
            else:
                draft, reply = self._write(safe, hits, notes)
                clock.lap("write")
        reply.trace_id, reply.found, reply.notes = uuid.uuid4().hex, found, notes
        self.traces.add({
            "trace_id": reply.trace_id, "at": time.time(), "username": username, "role": role, "question": safe[:guard.MAX_QUESTION],
            "answer": reply.answer, "outcome": reply.outcome, "sources": found, "notes": notes, "ms": clock.ms,
            "tokens_in": draft.tokens_in if draft else 0, "tokens_out": draft.tokens_out if draft else 0, "cost_usd": draft.cost if draft else 0.0,
            "brain": self.writer.name, "prompt_version": PROMPT_VERSION, "index_version": self.index.version})
        return reply

    def _write(self, question: str, hits: list[Hit], notes: list[str]):
        """Ask the writer, then distrust it. A bad or failed answer is replaced by the clause itself, which is always true."""
        evidence, draft, outcome = {h.chunk.id: h.chunk.text for h in hits}, None, "answered"
        try:
            draft = self.writer.write(question, hits)
            if not draft.covered:
                return draft, Reply(SAY["not_covered"], "not_covered")
            problems = guard.check_answer(draft.text, draft.sources, evidence)
        except Exception as error:  # the model is slow, down or over its limit: support still needs an answer
            problems = [f"writer_failed {type(error).__name__}"]
        if problems:
            notes += problems
            spent, draft, outcome = draft, OfflineWriter().write(question, hits), "fallback"
            if spent:
                draft.tokens_in, draft.tokens_out, draft.cost = spent.tokens_in, spent.tokens_out, spent.cost
        chunks = {h.chunk.id: h.chunk for h in hits}
        citations = [{"doc": chunks[s].doc, "title": chunks[s].title, "section": chunks[s].label, "quote": chunks[s].text} for s in draft.sources]
        return draft, Reply(draft.text, outcome, citations)


def ingest(settings: Settings, cutter: str = "clause") -> LocalIndex:
    chunks = [chunk for document in load(settings.policies) for chunk in CUTTERS[cutter](document)]
    index = LocalIndex.build(chunks, embedder_for(settings))
    index.save(settings.index_file)
    return index


def create(settings: Settings | None = None, traces=None) -> Copilot:
    settings = settings or Settings()
    if settings.vector_index:
        from .managed import S3VectorsIndex
        index = S3VectorsIndex.open(settings, embedder_for(settings))
    elif settings.index_file.exists():
        index = LocalIndex.load(settings.index_file, embedder_for(settings))
    else:
        index = ingest(settings)
    return Copilot(settings, index, writer_for(settings), traces or SqliteTraces(settings.traces_file), Glossary.load(settings.policies))
