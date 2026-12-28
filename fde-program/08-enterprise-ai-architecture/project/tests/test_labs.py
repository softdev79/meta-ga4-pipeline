import numpy as np

from serving.__main__ import batching, conversations, cost, kv_bytes, memory, serve, visitors
from vectors import __main__ as vectors


def test_memory_of_a_conversation():
    assert kv_bytes(32, 8, 128) == 128 * 1024                                # Llama 3.1 8B: 128 KB for every token
    assert conversations("8 billion", 16, 1000) < conversations("8 billion", 4, 1000)
    assert conversations("70 billion", 4, 1000) == 0 < conversations("70 billion", 4, 1000, card_gb=48)
    assert "8 billion, 16 bit" in memory() and "USD per month" in cost()


def test_joining_at_any_time_beats_waiting_for_the_group():
    people = visitors(3, 30)
    groups, any_time = serve(people, 16, continuous=False), serve(people, 16, continuous=True)
    kept = serve(people, 16, continuous=True, shared=600)
    assert any_time["tokens_per_s"] > 1.3 * groups["tokens_per_s"] and kept["first_p50"] < any_time["first_p50"] < groups["first_p50"]
    assert "join at any time" in batching()


def test_every_token_is_counted():
    people = visitors(3, 30)
    total = sum(length for _, length in people)
    for continuous in (True, False):
        r = serve(people, 16, continuous=continuous)
        assert round(r["tokens_per_s"] * r["minutes"] * 60) == total


def test_filter_inside_the_search_finds_ten(monkeypatch):
    lines = vectors.filtering().splitlines()[4:]
    assert all(line.endswith("10.0 of 10") for line in lines) and lines[-1].split()[1] == "0.1"


def test_rescoring_repairs_the_small_index():
    data, asked, _ = vectors.make(3000, 64, 20)
    truth = np.argsort(-(asked @ data.T), axis=1)[:, :10]
    noisy = np.argsort(-(np.round(asked * 8) @ np.round(data * 8).T), axis=1)
    rough = vectors.right(noisy[:, :10], truth)
    repaired = vectors.right(np.vstack([vectors.rescore(data, q, c) for q, c in zip(asked, noisy[:, :100])]), truth)
    assert rough < 0.95 < repaired
