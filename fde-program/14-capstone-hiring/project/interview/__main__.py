"""A mock interview on your own computer. It asks, you answer, and it shows you what was missing.

    python -m interview                            eight questions from the whole program
    python -m interview --module 3 --module 5 --questions 5
    python -m interview weak                       once more what went badly
    python -m interview progress                   where you stand
    python -m interview sheet --module 3           pages for a friend who plays the interviewer
    python -m interview book                       all questions with answers, as one document

The program only looks for words. It cannot hear whether you are convincing. So do the last rounds with a person.
"""
from __future__ import annotations

import argparse
import datetime
import json
import random
import re
import sys
import textwrap
import tomllib
from pathlib import Path

HERE = Path(__file__).parent
RESULTS = Path("runs/interview.json")
FOLDERS = ["", "01-fde-launchpad", "02-ingestion-pipeline", "03-platform-backend", "04-ops-dashboard", "05-production-rag", "06-agents-integration", "07-system-design", "08-enterprise-ai-architecture",
           "09-linux-networking-shell", "10-docker-kubernetes", "11-aws-terraform", "12-reliability-ha-dr", "13-security-incident-response", "14-capstone-hiring"]
LEVELS = {1: "warm-up", 2: "normal", 3: "hard"}
OWN_STORY = "(This is an example. Tell your own story: an interviewer asks back three times, and a borrowed story breaks at the second.)"


def bank(modules: list[int] | None = None) -> list[dict]:
    """All questions, with an id like 3.2"""
    questions = []
    for path in sorted((HERE / "bank").glob("*.toml")):
        module = int(path.stem)
        if modules and module not in modules:
            continue
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        questions += [{**q, "id": f"{module}.{n}", "module": module, "topic": data["topic"]} for n, q in enumerate(data["q"], 1)]
    return questions


def judge(answer: str, q: dict) -> list[str]:
    """What an interviewer would have waited for in vain"""
    return [label for label, pattern in q["must"] if not re.search(rf"(?<![a-z])(?:{pattern})", answer, re.I | re.S)]       # at the beginning of a word: "port" is not in "important"


def remarks(answer: str) -> list[str]:
    words, found = len(answer.split()), []
    if words < 40:
        found.append(f"Only {words} words. Say why, and give an example.")
    if words > 260:
        found.append(f"{words} words are {words / 130:.0f} minutes. After two minutes nobody listens any more. Begin with the answer, then the reason.")
    if words >= 40 and not re.search(r"\b(?:I|we|my|our)\b.{0,80}\b(?:built|build|did|measured|saw|tried|wrote|had|made|found|used|tested|learned)\b|in (?:my|our) (?:project|lab|test)|meridian", answer, re.I | re.S):
        found.append("One sentence from your own project would make this answer much stronger: \"In my project ...\"")
    return found


def results() -> dict:
    return json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {}


def choose(questions: list[dict], number: int, seen: dict) -> list[dict]:
    """New ones and weak ones first, at most two from one module, easy before hard"""
    random.shuffle(questions)
    questions.sort(key=lambda q: seen.get(q["id"], {}).get("share", 0.5))
    limit, chosen = (2 if len({q["module"] for q in questions}) >= number / 2 else number), []
    for q in questions:
        if len(chosen) < number and sum(c["module"] == q["module"] for c in chosen) < limit:
            chosen.append(q)
    return sorted(chosen, key=lambda q: q["level"])


def show(text: str, indent: str = "  ") -> None:
    print(textwrap.fill(text, 100, initial_indent=indent, subsequent_indent=indent))


def listen() -> str | None:
    lines = []
    while True:
        try:
            line = input("  > ")
        except EOFError:
            return "\n".join(lines) or None
        if line.strip() == "/quit":
            return None
        if not line.strip() and lines:
            return "\n".join(lines)
        if line.strip():
            lines.append(line)


def talk(questions: list[dict], seen: dict) -> int:
    print("Answer as you would speak. An empty line ends your answer. /quit ends the interview.")
    shares = []
    for n, q in enumerate(questions, 1):
        print(f"\nQuestion {n} of {len(questions)}   ({LEVELS[q['level']]}, module {q['module']}: {q['topic']})\n")
        show(q["ask"])
        print()
        if (answer := listen()) is None:
            break
        missing = judge(answer, q)
        said = [label for label, _ in q["must"] if label not in missing]
        shares.append(len(said) / len(q["must"]))
        print("\n" + "".join(f"  yes      {label}\n" for label in said) + "".join(f"  missing  {label}\n" for label in missing), end="")
        for remark in remarks(answer):
            show(remark, "  tip      ")
        print("\n  A good answer:")
        show(q["model"], "    ")
        if q["module"] == 14:
            show(OWN_STORY, "    ")
        print("\n  They ask back: " + q["back"] + "   (Say your answer aloud. Then go on.)")
        seen[q["id"]] = {"share": round(shares[-1], 2), "tries": seen.get(q["id"], {}).get("tries", 0) + 1, "day": datetime.date.today().isoformat()}
        RESULTS.parent.mkdir(exist_ok=True)
        RESULTS.write_text(json.dumps(seen, indent=1), encoding="utf-8")
    if shares:
        print(f"\nYou said {sum(shares) / len(shares):.0%} of what an interviewer waits for, in {len(shares)} answers.  Where you stand:  python -m interview progress")
    return 0


def progress(seen: dict) -> int:
    print(f"{'module':<34}{'asked':>8}{'result':>9}   what to read again")
    for module in range(1, 15):
        questions = bank([module])
        known = [seen[q["id"]]["share"] for q in questions if q["id"] in seen]
        share = sum(known) / len(known) if known else None
        weak = [q["id"] for q in questions if q["id"] in seen and seen[q["id"]]["share"] < 0.6]
        print(f"{FOLDERS[module]:<34}{len(known):>4} / {len(questions)}{f'{share:.0%}' if known else '-':>8}   {'questions ' + ', '.join(weak) if weak else ''}")
    return 0


def sheet(questions: list[dict]) -> str:
    """Pages for a person who asks. Tick what you hear."""
    lines = ["# Interview sheet", "", "Ask the question, and then say nothing for a while. Silence is allowed. Tick what you hear, ask back once, and tell the person at the end one thing that was good and one thing that they should change.", ""]
    for q in questions:
        lines += [f"## {q['id']} {q['ask']}", "", *[f"- [ ] {label}" for label, _ in q["must"]], "", f"Ask back: *{q['back']}*", ""]
    return "\n".join(lines)


def book(questions: list[dict]) -> str:
    """Everything, to read"""
    lines, module = ["# The interview book", "", f"{len(questions)} questions with an answer that takes about one minute. Do not learn them by heart. Read one, close the book, and say it in your own words with your own example.", ""], 0
    for q in questions:
        if q["module"] != module:
            module = q["module"]
            lines += [f"## Module {module}: {q['topic']}", ""] + ([f"*{OWN_STORY[1:-1]}*", ""] if module == 14 else [])
        lines += [f"### {q['id']} {q['ask']}", "", f"*Listens for: {'; '.join(label for label, _ in q['must'])}.*", "", q["model"], "", f"**They ask back:** {q['back']}", ""]
    return "\n".join(lines)


def main() -> int:
    p = argparse.ArgumentParser(prog="python -m interview", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", nargs="?", default="talk", choices=["talk", "weak", "progress", "sheet", "book"])
    p.add_argument("--module", type=int, action="append", choices=range(1, 15), metavar="1-14")
    p.add_argument("--questions", type=int, default=8)
    a = p.parse_args()
    seen, questions = results(), bank(a.module)
    if a.what == "progress":
        return progress(seen)
    if a.what in ("sheet", "book"):
        print({"sheet": sheet, "book": book}[a.what](questions))
        return 0
    if a.what == "weak":
        questions = [q for q in questions if seen.get(q["id"], {}).get("share", 1) < 0.6]
        if not questions:
            print("Nothing was below 60 percent.")
            return 0
    return talk(choose(questions, a.questions, seen), seen)


if __name__ == "__main__":
    sys.exit(main())
