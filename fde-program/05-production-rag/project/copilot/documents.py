"""Read the policy files and cut them into chunks. How you cut decides what can be found later."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from .guard import looks_like_attack

NEEDED = ("id", "title", "status", "effective", "owner", "audience")


class BadDocument(ValueError):
    pass


@dataclass(frozen=True)
class Chunk:
    id: str  # "returns 1.2"
    doc: str  # "returns"
    title: str  # "Returns policy"
    label: str  # "1.2"
    heading: str  # "How long customers have"
    text: str
    audience: tuple[str, ...]
    covers: tuple[str, ...]  # the clauses inside, so that the tests can compare different ways of cutting

    @property
    def searchable(self) -> str:
        """The clause alone says "within 10 days after delivery". With title and heading around it, search knows what it is about."""
        return f"{self.title}. {self.heading}. {self.text}"


@dataclass(frozen=True)
class Document:
    meta: dict[str, str]
    clauses: list[tuple[str, str, str]]  # (number, heading, text)

    @property
    def audience(self) -> tuple[str, ...]:
        return tuple(a.strip() for a in self.meta["audience"].split(","))


def read(path: Path) -> Document:
    match = re.match(r"---\n(.*?)\n---\n(.*)", path.read_text(encoding="utf-8"), re.S)
    if not match:
        raise BadDocument(f"{path.name}: the block between the two --- lines is missing")
    meta = dict(line.split(": ", 1) for line in match[1].splitlines())
    if missing := [key for key in NEEDED if key not in meta]:
        raise BadDocument(f"{path.name}: missing {', '.join(missing)}")
    heading, clauses = "", []
    for line in match[2].splitlines():
        if line.startswith("## "):
            heading = re.sub(r"^\d+\.\s*", "", line[3:])
        elif clause := re.match(r"\*\*(\d+\.\d+)\*\*\s+(.+)", line):
            clauses.append((clause[1], heading, clause[2]))
    if not clauses:
        raise BadDocument(f"{path.name}: no numbered clauses found")
    if looks_like_attack(match[2]):  # a policy file is a door into the prompt, so check who comes in
        raise BadDocument(f"{path.name}: contains text that talks to the AI model. A person must look at it first.")
    return Document(meta, clauses)


def load(folder: Path) -> list[Document]:
    """Only the documents that are valid today. An old policy in the index would give old answers with great confidence."""
    return [d for d in map(read, sorted(folder.glob("*.md"))) if d.meta["status"] == "active"]


def _chunk(doc: Document, label: str, heading: str, text: str, covers: list[str]) -> Chunk:
    m = doc.meta
    return Chunk(f"{m['id']} {label}", m["id"], m["title"], label, heading, text, doc.audience, tuple(f"{m['id']} {c}" for c in covers))


def by_clause(doc: Document) -> list[Chunk]:
    return [_chunk(doc, number, heading, text, [number]) for number, heading, text in doc.clauses]


def by_section(doc: Document) -> list[Chunk]:
    chunks = []
    for section in dict.fromkeys(number.split(".")[0] for number, _, _ in doc.clauses):
        inside = [c for c in doc.clauses if c[0].split(".")[0] == section]
        chunks.append(_chunk(doc, section, inside[0][1], " ".join(c[2] for c in inside), [c[0] for c in inside]))
    return chunks


def by_words(doc: Document, size: int = 40, overlap: int = 10) -> list[Chunk]:
    """What many tutorials do: cut every N words and hope. No title, no heading. It is here so that you can measure it."""
    stream = [(word, number) for number, _, text in doc.clauses for word in text.split()]
    chunks = []
    for n, start in enumerate(range(0, max(1, len(stream) - overlap), size - overlap), start=1):
        window = stream[start:start + size]
        chunks.append(_chunk(doc, f"part {n}", "", " ".join(w for w, _ in window), list(dict.fromkeys(c for _, c in window))))
    return chunks


CUTTERS = {"clause": by_clause, "section": by_section, "words": by_words}


def version(chunks: list[Chunk]) -> str:
    """Changes when any policy text changes. Every answer is stored with it, so we can explain old answers later."""
    return hashlib.sha256("\n".join(f"{c.id}|{c.text}|{c.audience}" for c in chunks).encode()).hexdigest()[:12]
