"""Checks for the Module 1 project. Run from the project folder:  python -m pytest -q"""
import json
import re
import sqlite3
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PROJECT / "sql-gym"), str(PROJECT / "legacy-db"), str(PROJECT / "core-schema")]
import build_core  # noqa: E402
import gym  # noqa: E402
import make_legacy  # noqa: E402
from questions import QUESTIONS  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def databases(tmp_path_factory):
    folder = tmp_path_factory.mktemp("dbs")
    build_core.build(folder / "core.db")
    make_legacy.build(folder / "legacy.db")
    gym.DATABASES = {"core": folder / "core.db", "legacy": folder / "legacy.db"}
    gym.HERE, gym.ANSWERS = folder, folder / "answers"
    gym.ANSWERS.mkdir()
    return folder


@pytest.mark.parametrize("item", QUESTIONS, ids=lambda i: f"q{i['id']:02d}")
def test_every_solution_passes_its_own_check(item):
    gym.answer_file(item).write_text(item["solution"])
    ok, message = gym.check(item)
    assert ok, message
    assert gym.run(item["db"], item["solution"]), "a question whose answer is empty teaches nothing"


def test_wrong_answers_get_a_useful_message():
    item = QUESTIONS[1]
    path = gym.answer_file(item)
    path.write_text("-- nothing here yet")
    assert "Write your SQL" in gym.check(item)[1]
    path.write_text("SELECT sku FROM products LIMIT 10")
    assert "column" in gym.check(item)[1]
    path.write_text("SELECT sku, name, unit_price_paise FROM products LIMIT 3")
    assert "row" in gym.check(item)[1]
    path.write_text("SELECT * FROM (" + item["solution"] + ") ORDER BY 3")
    assert "ORDER BY" in gym.check(item)[1]


def test_an_answer_cannot_change_the_data():
    with pytest.raises(gym.GymError, match="readonly|read-only"):
        gym.run("core", "DELETE FROM orders")


def test_free_queries_print_a_table_and_cannot_write(capsys):
    assert gym.main(["sql", "SELECT code, city FROM warehouses ORDER BY code"]) == 0
    assert "BHI   Bhiwandi" in capsys.readouterr().out
    assert gym.main(["sql", "--legacy", "SELECT COUNT(*) AS n FROM ORD_HDR"]) == 0
    assert "12000" in capsys.readouterr().out
    assert gym.main(["sql", "DELETE FROM orders"]) == 1
    assert "readonly" in capsys.readouterr().out


def test_core_schema_refuses_overselling(databases):
    con = sqlite3.connect(databases / "core.db")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("UPDATE inventory SET reserved = on_hand + 1 WHERE warehouse_id = 1 AND product_id = 1")
    con.close()


def test_legacy_truth_matches_what_is_in_the_database(databases):
    truth = json.loads((databases / "legacy_truth.json").read_text())
    con = sqlite3.connect(databases / "legacy.db")
    bad_qty = con.execute("SELECT COUNT(*) FROM ORD_DTL WHERE QTY <= 0").fetchone()[0]
    con.close()
    assert bad_qty == truth["bad_quantity"] > 0
    assert truth["orphan_customer"] > 0


def test_the_reference_queries_of_the_project_find_what_was_planted(databases, capsys):
    folder = Path(gym.__file__).resolve().parent.parent / "solution"
    truth = json.loads((databases / "legacy_truth.json").read_text())
    assert gym.main(["sql", "--legacy", (folder / "data-quality.sql").read_text()]) == 0
    assert re.search(rf"ALL TOGETHER.*  {len(truth['bad_orders'])}\n", capsys.readouterr().out)
    assert gym.main(["sql", (folder / "late-orders.sql").read_text()]) == 0
    assert "(10 rows)" in capsys.readouterr().out
