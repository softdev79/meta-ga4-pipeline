"""Every client can be understood, every number is right, and the points do what they should.   python -m pytest -q"""
import json
import statistics as st
from collections import Counter, defaultdict
from datetime import datetime

import pytest

from fdelab import __main__ as main
from fdelab import data, engine, speech

NAMES = list(engine.scenarios())


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


@pytest.mark.parametrize("name", NAMES)
def test_every_fact_opens_with_its_question(name):
    """Otherwise the report would give advice that does not work."""
    d = engine.Discovery(s := engine.load(name))
    for person in s["person"]:
        for fact in person["fact"]:
            d.known, d.left[person["id"]] = list(fact.get("after", [])), 30
            assert "open" in d.kinds(fact["question"]) or fact.get("hidden") or fact.get("show"), fact["question"]
            assert "solution" not in d.kinds(fact["question"]) and "jargon" not in d.kinds(fact["question"]), fact["question"]
            answer, found = d.ask(person["id"], fact["question"])
            assert found == fact["id"], (fact["id"], fact["question"], answer)


@pytest.mark.parametrize("name", NAMES)
def test_a_client_has_time_for_the_important_things(name):
    s = engine.load(name)
    for p in s["person"]:
        important = sum(f.get("weight", 1) >= 2 for f in p["fact"])
        assert important * engine.MINUTES_PER_QUESTION < p["minutes"] <= (len(p["fact"]) + 4) * engine.MINUTES_PER_QUESTION, p["name"]


@pytest.mark.parametrize("name", NAMES)
def test_the_model_answers_get_all_points(name):
    s = engine.load(name)
    for c in s["challenge"] + [s["problem"]]:
        assert engine.judge(c["model"], c) == ([], []), c.get("question", "problem")
        assert set(c.get("followup", {})) <= {label for label, _ in c["must"]}
    for c in s["choice"]:
        assert sorted(o["points"] for o in c["option"])[-1] == 3 and [o["points"] for o in c["option"]].count(3) == 1
    facts = {f["id"] for p in s["person"] for f in p["fact"]}
    assert all(set(pair) <= facts for pair in s["conflict"])


def test_people_do_not_help_somebody_who_sells():
    d = engine.Discovery(engine.load("meridian-legacy"))
    assert d.ask("arjun", "Do you want a dashboard with AI?")[1] is None
    assert d.ask("arjun", "Is the data wrong sometimes?") == ("Mistakes? Sure, there are some.", None), "a yes-or-no question gets a short answer"
    assert d.ask("arjun", "Where do the wrong dates come from?")[1] == "a-date"
    assert d.ask("arjun", "Where do the wrong dates come from?")[0].startswith("As I said")
    assert d.ask("arjun", "How do you use the Excel sheet?")[1] is None, "this one has to be seen"
    assert d.ask("arjun", "Can you show me the Excel sheet?")[1] == "a-excel"
    while d.left["arjun"] > 0:
        d.ask("arjun", "Hm?")
    assert "has left" in d.ask("arjun", "How do you work?")[0]


def play(name: str, lines: list[str]) -> main.Game:
    script = iter(lines)
    game = main.Game(engine.load(name), ask=lambda _: next(script), say=lambda _="": None)
    game.play()
    return game


def perfect(name: str) -> list[str]:
    s, lines, notes = engine.load(name), [], []
    for p in s["person"]:
        lines.append(f"/talk {p['id']}")
        for f in sorted(p["fact"], key=lambda f: -f.get("weight", 1))[: p["minutes"] // engine.MINUTES_PER_QUESTION]:
            lines.append(f["question"])
            notes.append(f["id"])
    lines += ["/next", " ".join(str(notes.index(f) + 1) for f in s["conflict"][0])] + [str(c["answer"]) for c in s["check"]] + [s["problem"]["model"]]
    import random
    for n, c in enumerate(s["choice"]):
        options = list(c["option"])
        random.Random(f"{name}{n}").shuffle(options)
        lines.append("abcd"[[o["points"] for o in options].index(3)])
    return lines + [c["model"] for c in s["challenge"]]


@pytest.mark.parametrize("name", NAMES)
def test_a_very_good_engineer_gets_almost_all_points(name):
    game = play(name, perfect(name))
    points = game.score()
    assert sum(a for a, _ in points.values()) >= 97, points
    report = (main.RUNS / f"{name}-report.md").read_text()
    assert "of 100 points" in report and "None" not in report


def test_somebody_who_only_talks_gets_few_points():
    s = engine.load("meridian-legacy")
    lines = ["Do you want an AI?", "We can build a dashboard, right?", "Is the API slow?", "What if we use Kubernetes?", "Do you like it?", "/next", ""] + ["0"] * len(s["check"]) + ["We need AI."] + ["a"] * len(s["choice"])
    for _ in s["challenge"]:
        lines += ["It will never fail, 100% guaranteed.", "Trust me."]
    points = play("meridian-legacy", lines).score()
    assert sum(a for a, _ in points.values()) < 35, points


def test_the_game_can_be_interrupted():
    script = iter(["Where do the wrong dates come from?", "/talk arjun", "Where do the wrong dates come from?", "/quit"])
    game = main.Game(engine.load("meridian-legacy"), ask=lambda _: next(script), say=lambda _="": None)
    with pytest.raises(SystemExit):
        game.play()
    again = main.Game(engine.load("meridian-legacy"))
    assert again.resume() and again.d.known == ["a-date"] and again.state["talking_to"] == "arjun"
    assert json.loads(again.file.read_text())["act"] == 1


def test_a_model_may_choose_words_but_not_numbers():
    person = {"name": "Arjun", "role": "Manager", "mood": "quick"}
    ask = lambda reply: speech.careful(lambda system, text: reply)(person, "Meridian", "How many?", "In October 420 orders were late.")
    assert ask("Well, 420 orders in October, that hurt!") == "Well, 420 orders in October, that hurt!"
    assert ask("Around 400 orders in October.") == "In October 420 orders were late."
    assert ask("Many, many orders.") == "In October 420 orders were late."


# ---- the numbers in the scenarios are the numbers in the data ----

t = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M")


def readable(s: str) -> bool:
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%y"):
        try:
            return bool(datetime.strptime(s, f))
        except ValueError:
            pass
    return False


def numbers(pack: str) -> list[float]:
    d = data.make(pack)
    if pack == "locked_room":
        rows = d["export-sample.csv"]
        one = {x["order_no"]: x for x in rows}.values()
        return [sum(not readable(x["order_date"]) for x in one), len(rows) - len(one), len({x["warehouse"] for x in rows} - {"BLR", "GGN"})]
    if pack == "tickets":
        rows = d["tickets.csv"]
        hard = [x for x in rows if x["topic"] in ("refund", "return")]
        return [100 * len(hard) / len(rows), st.median(x["minutes_to_answer"] for x in hard), 100 * sum(x["language"] != "en" for x in rows) / len(rows)]
    if pack == "kestrel":
        ships, scans, calls = d.values()
        failed = [x for x in ships if x["tries"] > 1 or x["result"] != "delivered"]
        return [100 * Counter(x["about"] for x in calls)["where is my parcel"] / len(calls), st.median((t(x["arrived_at"]) - t(x["scanned_at"])).total_seconds() / 3600 for x in scans), 100 * sum(not x["address"].startswith("House") for x in failed) / len(failed)]
    if pack == "sahyadri":
        visits, sent = d.values()
        by = {x["appointment"]: x for x in sent}
        good = [x for x in visits if by[x["appointment"]]["state"] == "delivered" and t(by[x["appointment"]]["sent_at"]).hour < 21]
        missed = lambda q: 100 * sum(x["came"] == "no" for x in q) / len(q)
        return [100 * sum(t(x["sent_at"]).hour >= 21 for x in sent) / len(sent), missed(good), 100 * sum(bool(x["note"]) for x in visits) / sum(x["came"] == "no" for x in visits)]
    claims, steps = d.values()
    per = defaultdict(list)
    for x in steps:
        per[x["claim"]].append(x)
    days = lambda a, b: (t(b["at"]) - t(a["at"])).total_seconds() / 86400
    total = [days(v[0], v[-1]) for v in per.values()]
    waiting = [sum(days(a, b) for a, b in zip(v, v[1:], strict=False) if b["step"] == "paper arrived") for v in per.values()]
    return [st.mean(total), 100 * sum(waiting) / sum(total), 100 * sum(x["requests_for_papers"] > 0 for x in claims) / len(claims)]


@pytest.mark.parametrize("name", NAMES)
def test_the_right_answers_are_right(name):
    s = engine.load(name)
    for check, real in zip(s["check"], numbers(s["data"]), strict=True):
        assert abs(check["answer"] - real) <= min(check.get("tolerance", 0), 1), (check["question"], check["answer"], real)
    assert data.make(s["data"]) == data.make(s["data"])
