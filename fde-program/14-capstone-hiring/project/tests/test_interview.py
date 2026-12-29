"""Every model answer must pass its own test, and nobody gets points for repeating the question."""
import subprocess
import sys
from pathlib import Path

import pytest

from interview import __main__ as i

HERE = Path(__file__).parents[1]
BANK = i.bank()


@pytest.mark.parametrize("q", BANK, ids=[q["id"] for q in BANK])
def test_a_question_is_fair(q):
    assert not i.judge(q["model"], q), "the model answer misses its own points"
    assert 60 <= len(q["model"].split()) <= 150, "about one minute"
    assert 2 <= len(q["must"]) <= 5 and q["level"] in i.LEVELS and q["back"].endswith("?") or q["back"].endswith(".")
    parrot = len(q["must"]) - len(i.judge(q["ask"], q))
    assert parrot / len(q["must"]) <= 0.5, "repeating the question gives too many points"


def test_there_is_enough_of_everything():
    assert len(BANK) >= 100 and {q["module"] for q in BANK} == set(range(1, 15))
    assert len({q["ask"] for q in BANK}) == len(BANK)
    assert all((HERE.parents[1] / folder).is_dir() for folder in i.FOLDERS[1:])


def test_empty_talk_gets_nothing():
    empty = "That is a very good question. I think it always depends on the situation, and communication is extremely important to me."
    average = sum(1 - len(i.judge(empty, q)) / len(q["must"]) for q in BANK) / len(BANK)
    assert average < 0.12, average


def test_remarks():
    assert "Only 3 words" in i.remarks("I use Docker.")[0]
    assert any("minutes" in r for r in i.remarks("word " * 300))
    assert any("own project" in r for r in i.remarks("It depends on many things. " * 10))
    assert not i.remarks("In my project I measured it. " * 10)


def run(folder, *args, text=""):
    return subprocess.run([sys.executable, "-m", "interview", *args], cwd=folder, input=text, capture_output=True, text=True, env={"PYTHONPATH": str(HERE), "PATH": "/usr/bin:/bin"}, check=False)


def test_a_whole_interview(tmp_path):
    talked = run(tmp_path, "--module", "3", "--questions", "2", text="With an idempotency key.\n\nI do not know.\n\n")
    assert talked.returncode == 0 and "Question 2 of 2" in talked.stdout and "A good answer" in talked.stdout, talked.stderr
    assert (tmp_path / "runs/interview.json").exists()
    assert "03-platform-backend" in run(tmp_path, "progress").stdout
    assert "Question 1 of" in run(tmp_path, "weak", text="/quit\n").stdout


def test_papers(tmp_path):
    assert run(tmp_path, "sheet", "--module", "9").stdout.count("Ask back") == 8
    assert run(tmp_path, "book").stdout.count("### ") == len(BANK)


def test_choose_is_mixed():
    chosen = i.choose(i.bank(), 8, {})
    assert len(chosen) == 8 and max(sum(c["module"] == q["module"] for c in chosen) for q in chosen) <= 2
    assert [q["level"] for q in chosen] == sorted(q["level"] for q in chosen)
