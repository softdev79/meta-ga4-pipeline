import json

import pytest

from copilot.embed import OfflineEmbedder
from copilot.index import LocalIndex, fuse


def test_rank_fusion_prefers_what_both_searches_like():
    order = [item for item, _ in fuse([[1, 2, 3], [4, 2, 5]])]
    assert order[0] == 2


def test_spelling_mistakes(copilot):
    assert copilot.index.search("waranty on powr bank", "support")[0].chunk.id == "warranty 1.2"
    assert copilot.index.spell("zebra") == "zebra"


def test_a_role_never_sees_a_hidden_clause(copilot):
    question = "Up to what amount can a support agent approve refunds?"
    assert copilot.index.search(question, "support")[0].chunk.doc == "refund-limits"
    assert all(h.chunk.doc != "refund-limits" for h in copilot.index.search(question, "ops", k=80))


def test_saved_and_loaded_index_gives_the_same_answers(copilot, tmp_path):
    copilot.index.save(tmp_path / "i.json")
    again = LocalIndex.load(tmp_path / "i.json", OfflineEmbedder())
    question = "refund for cash on delivery"
    assert again.version == copilot.index.version
    assert [h.chunk.id for h in again.search(question, "support")] == [h.chunk.id for h in copilot.index.search(question, "support")]


def test_vectors_from_another_model_are_refused(copilot, tmp_path):
    copilot.index.save(tmp_path / "i.json")
    data = json.loads((tmp_path / "i.json").read_text()) | {"embedder": "some-other-model"}
    (tmp_path / "i.json").write_text(json.dumps(data))
    with pytest.raises(ValueError, match="copilot ingest"):
        LocalIndex.load(tmp_path / "i.json", OfflineEmbedder())


def test_vectors_have_length_one():
    vector = OfflineEmbedder().one("How long can shoes be returned?")
    assert sum(x * x for x in vector) == pytest.approx(1)
