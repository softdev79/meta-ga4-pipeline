"""How do you find the nearest neighbours in 50,000 vectors, and later in 50 million?

    python -m vectors bench      exact search against three clever indexes: speed, memory, and how many right results get lost
    python -m vectors filter     search first and filter by role later? Count how many results are left.
"""
from __future__ import annotations

import sys
import time

import faiss
import numpy as np

SIZE, DIM, QUESTIONS, K = 50_000, 128, 300, 10
faiss.omp_set_num_threads(1)  # one core for everybody, so the comparison is fair


def make(size: int = SIZE, dim: int = DIM, questions: int = QUESTIONS, seed: int = 7) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Texts come in topics, so our vectors come in 500 groups. Returns (vectors, questions, topic of every vector)."""
    rng = np.random.default_rng(seed)
    unit = lambda x: (x / np.linalg.norm(x, axis=1, keepdims=True)).astype("float32")
    centers = unit(rng.normal(size=(500, dim)))
    topic = rng.integers(0, 500, size)
    vectors = unit(centers[topic] + 0.09 * rng.normal(size=(size, dim)))
    asked = vectors[rng.integers(0, size, questions)] + 0.05 * rng.normal(size=(questions, dim))
    return vectors, unit(asked), topic


def right(found: np.ndarray, truth: np.ndarray) -> float:
    """Recall: how many of the true ten best did we find?"""
    return float(np.mean([len(set(f) & set(t)) / len(t) for f, t in zip(found, truth)]))


def bytes_of(index) -> int:
    return len(faiss.serialize_index(index))


def bench() -> str:
    vectors, asked, _ = make()
    exact = faiss.IndexFlatIP(DIM)
    exact.add(vectors)
    truth = exact.search(asked, K)[1]
    lines = [f"{SIZE:,} vectors with {DIM} numbers each, {QUESTIONS} questions, the {K} best results", "",
             f"{'index':<34}{'build s':>8}{'MB':>7}{'ms per question':>17}{'found of the true ten':>24}", "-" * 90]

    def row(name: str, index, build: float) -> None:
        start = time.perf_counter()
        found = np.vstack([index.search(q[None], K)[1] for q in asked])  # one by one, like real visitors
        ms = (time.perf_counter() - start) / len(asked) * 1000
        lines.append(f"{name:<34}{build:>8.1f}{bytes_of(index) / 1e6:>7.1f}{ms:>17.2f}{right(found, truth):>24.0%}")

    row("exact: compare with all", exact, 0)
    start = time.perf_counter()
    graph = faiss.IndexHNSWFlat(DIM, 16, faiss.METRIC_INNER_PRODUCT)
    graph.hnsw.efConstruction = 80
    graph.add(vectors)
    build = time.perf_counter() - start
    for effort in (10, 40, 160):
        graph.hnsw.efSearch = effort
        row(f"HNSW graph, look at {effort}", graph, build)
    start = time.perf_counter()
    lists = faiss.IndexIVFFlat(faiss.IndexFlatIP(DIM), DIM, 256, faiss.METRIC_INNER_PRODUCT)
    lists.train(vectors)
    lists.add(vectors)
    build = time.perf_counter() - start
    for effort in (1, 4, 16):
        lists.nprobe = effort
        row(f"IVF, open {effort} of 256 drawers", lists, build)
    start = time.perf_counter()
    small = faiss.IndexIVFPQ(faiss.IndexFlatIP(DIM), DIM, 256, 32, 8, faiss.METRIC_INNER_PRODUCT)
    small.train(vectors)
    small.add(vectors)
    small.nprobe = 16
    row("IVF + PQ, 32 bytes per vector", small, time.perf_counter() - start)
    start = time.perf_counter()
    found = np.vstack([rescore(vectors, q, small.search(q[None], 100)[1][0]) for q in asked])
    ms = (time.perf_counter() - start) / len(asked) * 1000
    lines.append(f"{'the same, then rescore the top 100':<34}{'':>8}{'':>7}{ms:>17.2f}{right(found, truth):>24.0%}")
    return "\n".join(lines)


def rescore(vectors: np.ndarray, question: np.ndarray, candidates: np.ndarray) -> np.ndarray:
    """The small index is a rough sieve. For its 100 best we read the full vectors (from disk is fine) and compare exactly."""
    candidates = candidates[candidates >= 0]
    return candidates[np.argsort(-(vectors[candidates] @ question))[:K]]


def filtering() -> str:
    """Some documents are only for managers. If you filter after the search, the hidden ones have already taken the places."""
    vectors, asked, _ = make(20_000)
    exact = faiss.IndexFlatIP(DIM)
    exact.add(vectors)
    rng = np.random.default_rng(3)
    lines = ["The question: give me the ten best documents that I am allowed to see.", "",
             f"{'allowed for this role':<24}{'filter after the search':>26}{'ask for 5 times more':>24}{'filter inside the search':>27}", "-" * 101]
    for share in (0.5, 0.2, 0.05, 0.01):
        allowed = rng.random(len(vectors)) < share
        ids = np.flatnonzero(allowed)
        inside = faiss.SearchParameters(sel=faiss.IDSelectorBatch(ids))
        after = np.mean([allowed[exact.search(q[None], K)[1][0]].sum() for q in asked])
        more = np.mean([min(K, allowed[exact.search(q[None], 5 * K)[1][0]].sum()) for q in asked])
        within = np.mean([(exact.search(q[None], K, params=inside)[1][0] >= 0).sum() for q in asked])
        lines.append(f"{share:<24.0%}{after:>21.1f} of 10{more:>18.1f} of 10{within:>21.1f} of 10")
    return "\n".join(lines)


if __name__ == "__main__":
    commands = {"bench": bench, "filter": filtering}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    print(commands[sys.argv[1]]())
