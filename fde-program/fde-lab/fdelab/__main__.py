"""The FDE Lab. You are the engineer, the client is played by the computer.

    python -m fdelab                          which clients are there?
    python -m fdelab play meridian-legacy     begin, or go on where you stopped     (--new: from the start)
    python -m fdelab report meridian-legacy   your last report once more
    python -m fdelab teach meridian-legacy    everything the people know. For trainers, or for a friend who plays the client

Free and without internet. With --brain ollama or --brain bedrock a language model chooses the words, the rules stay the same.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
import textwrap
from pathlib import Path

from . import data, engine, speech

RUNS = Path("runs")


class Game:
    def __init__(self, scenario: dict, brain: str = "offline", ask=input, say=print) -> None:
        self.s, self.ask, self.out, self.speak = scenario, ask, say, speech.BRAINS[brain]
        self.d = engine.Discovery(scenario)
        self.file = RUNS / f"{scenario['name']}.json"
        self.state = {"act": 1, "talking_to": scenario["person"][0]["id"], "checks": {}, "doubts": "", "problem": "", "choices": [], "defence": []}

    # ---- keep the game, so that you can close the window ----

    def save(self) -> None:
        RUNS.mkdir(exist_ok=True)
        self.file.write_text(json.dumps(self.state | {"known": self.d.known, "asked": self.d.asked, "left": self.d.left}, indent=1, ensure_ascii=False), encoding="utf-8")

    def resume(self) -> bool:
        if not self.file.exists():
            return False
        old = json.loads(self.file.read_text(encoding="utf-8"))
        self.d.known, self.d.asked, self.d.left = old.pop("known"), old.pop("asked"), old.pop("left")
        self.state = old
        return True

    def say(self, text: str = "") -> None:
        for paragraph in text.split("\n"):
            self.out(textwrap.fill(paragraph, 110, subsequent_indent="  " if paragraph.startswith(("  ", "- ")) else "") if len(paragraph) > 110 else paragraph)

    # ---- act 1 ----

    def people(self) -> None:
        for p in self.s["person"]:
            self.say(f"  {p['id']:<8} {p['name']}, {p['role']}   ({self.d.left[p['id']]} minutes left)")

    def notes(self) -> None:
        for n, f in enumerate(self.d.known, 1):
            fact = self.d.facts[f]
            self.say(f"  {n:2}. {self.d.people[fact['person']]['name'].split()[0]}: {fact['text']}")
        if not self.d.known:
            self.say("  Nothing yet. Ask somebody.")

    def discovery(self) -> None:
        self.say(f"\n==== ACT 1: DISCOVERY ====\nFind out what is really going on. Every question costs {engine.MINUTES_PER_QUESTION} minutes of somebody's time.\n")
        self.people()
        self.say("\nType a question.   /talk NAME   /notes   /data   /brief   /people   /next (I know enough)   /quit (saves)\n")
        greeted, misses = {a["who"] for a in self.d.asked}, 0
        while True:
            who = self.state["talking_to"]
            person = self.d.people[who]
            if who not in greeted:
                greeted.add(who)
                self.say(f"{person['name']}: {person['hello']}")
            line = self.ask(f"{who}> ").strip()
            word, _, rest = line.partition(" ")
            if not line:
                continue
            if word == "/quit":
                self.save()
                raise SystemExit("Saved. Come back with the same command.")
            if word == "/next":
                break
            if word == "/talk":
                if rest in self.d.people:
                    self.state["talking_to"] = rest
                else:
                    self.say(f"Who? There are: {', '.join(self.d.people)}")
            elif word in ("/notes", "/people"):
                self.notes() if word == "/notes" else self.people()
            elif word == "/brief":
                self.say(self.s["brief"])
            elif word == "/data":
                self.data()
            elif word.startswith("/"):
                self.say("I know: /talk NAME, /notes, /data, /brief, /people, /next, /quit")
            else:
                answer, new = self.d.ask(who, line)
                self.say(f"{person['name'].split()[0]}: {self.speak(person, self.s['client'], line, answer)}")
                misses = 0 if new else misses + 1
                if misses == 3:
                    self.say("  (A tip: ask about their work. What happens, how often, what does it cost, what goes wrong, can I see it?)")
                    misses = 0
            self.save()
        self.after_the_talks()

    def data(self) -> None:
        if "data" not in self.s:
            self.say("This client has not given you any data.")
            return
        for name, rows in data.make(self.s["data"]).items():
            RUNS.mkdir(exist_ok=True)
            path = RUNS / name
            with path.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            self.say(f"  {path}   ({len(rows):,} rows)")
        self.say("Look at it with a spreadsheet, SQL or Python. At the end of this act I will ask you:")
        for n, c in enumerate(self.s.get("check", []), 1):
            self.say(f"  {n}. {c['question']}")

    def after_the_talks(self) -> None:
        self.say("\nYour notes:")
        self.notes()
        if self.s.get("conflict"):
            self.state["doubts"] = self.ask("\nDid two people tell you different things? Type the numbers of the two notes (for example: 3 7), or press Enter: ").strip()
        for n, c in enumerate(self.s.get("check", []), 1):
            self.state["checks"][str(n)] = self.ask(f"From the data: {c['question']} ").strip()
        self.state["problem"] = self.ask("\nWrite to the sponsor in two or three sentences: who has which problem, how big is it, and why does it happen?\n> ").strip()
        self.state["act"] = 2
        self.save()

    # ---- act 2 ----

    def design(self) -> None:
        self.say("\n==== ACT 2: DESIGN ====\nYou have a week. Decide, and live with it. The client goes on having ideas.\n")
        for number, c in enumerate(self.s["choice"]):
            if number < len(self.state["choices"]):
                continue
            if "event" in c:
                self.say(f"*** {c['event']}\n")
            options = list(c["option"])
            random.Random(f"{self.s['name']}{number}").shuffle(options)
            self.say(c["question"])
            for letter, o in zip("abcd", options, strict=False):
                self.say(f"  {letter}) {o['text']}")
            pick = ""
            while pick not in "abcd"[: len(options)] or not pick:
                pick = self.ask("Your choice: ").strip().lower()[:1]
            chosen = options["abcd".index(pick)]
            self.state["choices"].append({"text": chosen["text"], "points": chosen["points"]})
            self.say(f"  -> {chosen['because']}\n")
            self.save()
        self.state["act"] = 3
        self.save()

    # ---- act 3 ----

    def defence(self) -> None:
        self.say("\n==== ACT 3: DEFENCE ====\nThe panel has read your proposal. Answer in one to three sentences, as you would say it.\n")
        for number, c in enumerate(self.s["challenge"]):
            if number < len(self.state["defence"]):
                continue
            self.say(f"{c['who']}: {c['question']}")
            answer = self.ask("> ").strip()
            missing, wrong = engine.judge(answer, c)
            second = ""
            if missing:
                self.say(f"{c['who'].split()[0]}: {c.get('followup', {}).get(missing[0], 'I still miss one thing: ' + missing[0] + '.')}")
                second = self.ask("> ").strip()
            still, wrong_2 = engine.judge(f"{answer} {second}", c)
            must = max(len(c.get("must", [])), 1)
            points = max(0.0, 1 - len(still) / must - 0.5 * (len(missing) - len(still)) / must - 0.34 * len(set(wrong + wrong_2)))
            self.state["defence"].append({"answer": answer, "second": second, "missing": still, "wrong": sorted(set(wrong + wrong_2)), "points": round(points, 2)})
            self.say("  (" + ("convinced" if points > 0.8 else "half convinced" if points >= 0.5 else "not convinced") + ("" if not still else ", nobody heard: " + ", ".join(still)) + ("" if not wrong_2 else "; it did not help that you said: " + ", ".join(sorted(set(wrong + wrong_2)))) + ")\n")
            self.save()
        self.state["act"] = 4
        self.save()

    # ---- the report ----

    def score(self) -> dict[str, tuple[int, int]]:
        facts, way = self.d.points()
        checks = self.s.get("check", [])
        right = sum(engine.close_enough(self.state["checks"].get(str(n), ""), c["answer"], c.get("tolerance", 0)) for n, c in enumerate(checks, 1))
        doubts = {self.d.known[int(n) - 1] for n in self.state["doubts"].replace(",", " ").split() if n.isdigit() and 0 < int(n) <= len(self.d.known)}
        seen = any(set(pair) == doubts for pair in self.s.get("conflict", []))
        missing, _ = engine.judge(self.state["problem"], self.s["problem"])
        best = sum(max(o["points"] for o in c["option"]) for c in self.s["choice"])
        return {"facts you found": (facts, 25), "the way you asked": (way, 8), "two stories that do not fit": (4 * seen, 4), "the data": (round(6 * right / max(len(checks), 1)), 6),
                "the problem in your words": (round(7 * (1 - len(missing) / len(self.s["problem"]["must"]))), 7), "design": (round(20 * sum(c["points"] for c in self.state["choices"]) / best), 20),
                "defence": (round(30 * sum(d["points"] for d in self.state["defence"]) / len(self.s["challenge"])), 30)}

    def report(self) -> str:
        score, q, n = self.score(), self.d.quality(), max(len(self.d.asked), 1)
        lines = [f"# Your report: {self.s['title']}", "", f"**{sum(a for a, _ in score.values())} of 100 points**", "", "| Part | Points |", "|---|---|"] + [f"| {k} | {a} of {b} |" for k, (a, b) in score.items()]
        lines += ["", "## Discovery", "", f"{len(self.d.asked)} questions, {round(100 * q['open'] / n)}% of them open (how, what, why, tell me, show me). " + (f"{q['solution']} times you talked about a solution. " if q["solution"] else "") + (f"{q['jargon']} times you used words of our trade. " if q["jargon"] else "") + (f"{q['leading']} times the answer was already in your question. " if q["leading"] else "")]
        bad = [a for a in self.d.asked if "open" not in a["kinds"] or len(a["kinds"]) > 1][:4]
        lines += [""] * bool(bad) + [f"- \"{a['question']}\": {', '.join(k for k in a['kinds'] if k != 'open') or 'open'}" for a in bad]
        missed = sorted((f for i, f in self.d.facts.items() if i not in self.d.known), key=lambda f: -f.get("weight", 1))
        if missed:
            lines += ["", "**What nobody told you, and a question that opens the door:**", ""] + [f"- {self.d.people[f['person']]['name'].split()[0]}: {f['text']}  \n  *\"{f['question']}\"*" for f in missed]
        for a, b in self.s.get("conflict", []):
            lines += ["", f"**These two did not fit together:** \"{self.d.facts[a]['text']}\" ({self.d.people[self.d.facts[a]['person']]['name']}) and \"{self.d.facts[b]['text']}\" ({self.d.people[self.d.facts[b]['person']]['name']})"]
        for n, c in enumerate(self.s.get("check", []), 1):
            lines += [""] * (n == 1) + [f"- Data: {c['question']} You said {self.state['checks'].get(str(n)) or 'nothing'}, right is {c['answer']}. {c.get('because', '')}"]
        missing, _ = engine.judge(self.state["problem"], self.s["problem"])
        lines += ["", "**The problem, in your words:** " + (self.state["problem"] or "(nothing)"), "", ("Still missing: " + ", ".join(missing) + ". " if missing else "") + f"An example: *{self.s['problem']['model']}*", "", "## Design", ""]
        for c, mine in zip(self.s["choice"], self.state["choices"], strict=False):
            best = max(c["option"], key=lambda o: o["points"])
            lines += [f"- {c['question']} You chose: {mine['text']} ({mine['points']} of {best['points']})" + ("" if mine["points"] == best["points"] else f"  \n  Better: {best['text']} {best['because']}")]
        lines += ["", "## Defence", ""]
        for c, d in zip(self.s["challenge"], self.state["defence"], strict=False):
            lines += [f"**{c['who']}: {c['question']}**", "", f"You: {d['answer']} {d['second']}".strip(), "", ("Missing: " + ", ".join(d["missing"]) + ". " if d["missing"] else "") + ("Better not: " + ", ".join(d["wrong"]) + ". " if d["wrong"] else "") + f"An example: *{c['model']}*", ""]
        return "\n".join(lines) + "\n"

    def play(self) -> None:
        self.say(f"{self.s['title']}\n{self.s['client']}\n\n{self.s['brief']}")
        for act in (self.discovery, self.design, self.defence)[self.state["act"] - 1:]:
            act()
        path = RUNS / f"{self.s['name']}-report.md"
        path.write_text(self.report(), encoding="utf-8")
        for k, (a, b) in (score := self.score()).items():
            self.say(f"  {k:<30} {a:>3} of {b}")
        self.say(f"  {'together':<30} {sum(a for a, _ in score.values()):>3} of 100\n\nThe whole report, with everything you did not find: {path}")


def teach(s: dict) -> str:
    lines = [f"# {s['title']}", "", s["brief"].strip(), "", "This page is for the person who plays the client. Tell only what you are asked for. Yes-or-no questions get a yes or a no.", ""]
    for p in s["person"]:
        lines += [f"## {p['name']}, {p['role']}", "", f"Mood: {p['mood']}. Begins with: \"{p['hello']}\" If you do not understand a question: \"{p['lost']}\"", ""]
        for f in p["fact"]:
            when = " (only to \"what else should I have asked?\")" if f.get("hidden") else " (only when somebody asks to see it)" if f.get("show") else ""
            lines += [f"- {'**Important.** ' if f.get('weight', 1) >= 3 else ''}{f['text']}{when} Opens with: *{f['question']}*"]
        lines += [""]
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", nargs="?", default="list", choices=["list", "play", "report", "teach"])
    p.add_argument("scenario", nargs="?")
    p.add_argument("--brain", default="offline", choices=list(speech.BRAINS))
    p.add_argument("--new", action="store_true")
    a = p.parse_args()
    if a.what == "list" or not a.scenario:
        for name in engine.scenarios():
            s = engine.load(name)
            print(f"  {name:<18} {s['title']}   ({s['belongs_to']}, about {s['minutes']} minutes)")
        print("\nBegin with:  python -m fdelab play meridian-legacy")
        return
    s = engine.load(a.scenario)
    if a.what == "teach":
        print(teach(s))
        return
    game = Game(s, a.brain)
    if a.what == "report":
        path = RUNS / f"{a.scenario}-report.md"
        print(path.read_text(encoding="utf-8") if path.exists() else "There is no report yet. Play first.")
        return
    if not a.new and game.resume():
        if game.state["act"] == 4:
            sys.exit("You have finished this one. Your report: python -m fdelab report " + a.scenario + "   Once more: add --new")
        print("(We go on where you stopped.)\n")
    try:
        game.play()
    except (EOFError, KeyboardInterrupt):
        game.save()
        sys.exit("\nSaved. Come back with the same command.")


if __name__ == "__main__":
    main()
