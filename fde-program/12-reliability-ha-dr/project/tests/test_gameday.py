import json

import pytest

import gameday


def customers(visits):
    c = object.__new__(gameday.Customers)
    c.seen = {"website": visits}
    return c


def test_the_dark_time_is_from_the_last_good_answer_to_the_next_one():
    visits = [(0.0, 0.1, True), (0.2, 0.3, True), (0.4, 0.5, False), (0.6, 0.7, False), (0.8, 0.85, True), (1.0, 1.1, True)]
    dark, failed, all_of_them, slowest = customers(visits).trouble("website", 0.0)
    assert (round(dark, 2), failed, all_of_them, round(slowest)) == (0.6, 2, 6, 100)


def test_no_error_means_no_trouble():
    assert customers([(0.0, 0.1, True), (3.0, 3.1, True)]).trouble("website", 0.0)[:2] == (0.0, 0)


def test_trouble_until_the_end_counts_too():
    assert customers([(0.0, 0.1, True), (0.2, 3.2, False), (3.4, 6.4, False)]).trouble("website", 0.0)[0] == pytest.approx(6.4)


def test_the_report_keeps_the_latest_result_of_each_experiment(monkeypatch, tmp_path):
    file = tmp_path / "results.jsonl"
    row = lambda held: json.dumps({"number": 1, "title": "x", "believed": "y", "held": held, "doors": {"website": {"dark": 2.0, "failed": 0 if held else 9}}})
    file.write_text(row(False) + "\n" + row(True) + "\n")
    monkeypatch.setattr(gameday, "RESULTS", file)
    assert gameday.report().splitlines()[2:] == ["| 1 | x | y | nothing | yes |"]


def test_every_experiment_that_waits_can_be_put_back():
    default = gameday.Experiment.__dataclass_fields__["undo"].default
    assert all(x.undo is not default for x in gameday.EXPERIMENTS.values() if x.hold) and set(gameday.EXPERIMENTS) == set(range(1, 8))
