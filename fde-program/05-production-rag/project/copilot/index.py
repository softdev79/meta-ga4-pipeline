"""Find the right clauses. Two searches with different strengths, joined into one list.

Keyword search (BM25) is strong when the customer uses the same words as the policy.
Vector search is strong when the words differ. Neither wins always, so we use both.
"""
from __future__ import annotations

import difflib
import json
import math
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from .documents import Chunk, version
from .text import words


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float
    evidence: float  # 0 to 1: how much of the question does this clause cover?
    part: int = 0  # which part of a question with several parts this answers


def fuse(rankings: list[list[int]], k: int = 60) -> list[tuple[int, float]]:
    """Reciprocal rank fusion. Scores from two searches cannot be compared, but positions can: 1st, 2nd, 3rd ..."""
    score: Counter[int] = Counter()
    for ranking in rankings:
        for position, item in enumerate(ranking, start=1):
            score[item] += 1 / (k + position)
    return score.most_common()


class LocalIndex:
    def __init__(self, chunks: list[Chunk], vectors: list[list[float]], embedder) -> None:
        self.chunks, self.vectors, self.embedder = chunks, vectors, embedder
        self.version = version(chunks)
        self.bags = [Counter(words(c.searchable)) for c in chunks]
        self.lengths = [sum(b.values()) for b in self.bags]
        self.average = sum(self.lengths) / max(1, len(chunks))
        seen = Counter(word for bag in self.bags for word in bag)
        self.rarity = {w: math.log(1 + (len(chunks) - n + 0.5) / (n + 0.5)) for w, n in seen.items()}
        self.unknown = sum(self.rarity.values()) / max(1, len(self.rarity))  # for words that no policy contains

    @classmethod
    def build(cls, chunks: list[Chunk], embedder) -> LocalIndex:
        return cls(chunks, embedder.many([c.searchable for c in chunks]), embedder)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        vectors = [[round(x, 6) for x in v] for v in self.vectors]
        path.write_text(json.dumps({"embedder": self.embedder.name, "chunks": [asdict(c) for c in self.chunks], "vectors": vectors}))

    @classmethod
    def load(cls, path: Path, embedder) -> LocalIndex:
        data = json.loads(path.read_text())
        if data["embedder"] != embedder.name:  # numbers from two different models cannot be compared
            raise ValueError(f"The index was made with {data['embedder']}, not {embedder.name}. Run: python -m copilot ingest")
        chunks = [Chunk(**{**c, "audience": tuple(c["audience"]), "covers": tuple(c["covers"])}) for c in data["chunks"]]
        return cls(chunks, data["vectors"], embedder)

    def _keywords(self, terms: list[str], allowed: list[int], k1: float = 1.2, b: float = 0.75) -> list[int]:
        scores = {}
        for i in allowed:
            bag, long = self.bags[i], self.lengths[i] / self.average
            score = sum(self.rarity[t] * bag[t] * (k1 + 1) / (bag[t] + k1 * (1 - b + b * long)) for t in set(terms) if t in bag)
            if score > 0:
                scores[i] = score
        return sorted(scores, key=scores.get, reverse=True)

    def _similar(self, question: str, allowed: list[int]) -> dict[int, float]:
        """All vectors have length 1, so this sum of products is the cosine: 1 means same direction, 0 means unrelated."""
        q = self.embedder.one(question)
        return {i: sum(x * y for x, y in zip(q, self.vectors[i], strict=True)) for i in allowed}

    def spell(self, term: str) -> str:
        """retrun -> return. Only for words that no policy contains, and only when a known word is very close."""
        if term in self.rarity or len(term) < 4 or term.isdigit():
            return term
        return next(iter(difflib.get_close_matches(term, self.rarity, n=1, cutoff=0.82)), term)

    def evidence(self, terms: list[str], i: int) -> float:
        """Which part of the question's meaningful words is in this clause? Rare words count more."""
        weight = {t: self.rarity.get(t, self.unknown) for t in set(terms)}
        return sum(w for t, w in weight.items() if t in self.bags[i]) / (sum(weight.values()) or 1)

    def search(self, question: str, role: str, k: int = 4, mode: str = "hybrid") -> list[Hit]:
        """The role filter comes first. Filtering afterwards would leak: "there is something, but I may not show it to you"."""
        allowed = [i for i, c in enumerate(self.chunks) if role in c.audience]
        terms, depth = [self.spell(t) for t in words(question)], 20
        rankings, similar = [], {}
        if mode in ("keyword", "hybrid"):
            rankings.append(self._keywords(terms, allowed)[:depth])
        if mode in ("vector", "hybrid"):
            similar = self._similar(question, allowed)
            rankings.append(sorted(similar, key=similar.get, reverse=True)[:depth])
        hits = []
        for i, score in fuse(rankings)[:k]:
            evidence = self.evidence(terms, i)
            if self.embedder.understands:  # a trained model sees that "sneaker" is close to "shoes"; count that as evidence too
                evidence = max(evidence, similar.get(i, 0))
            hits.append(Hit(self.chunks[i], round(score, 5), round(evidence, 3)))
        return hits
