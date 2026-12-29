"""Meridian SQL gym: 40 exercises with an automatic checker. No server, no installs beyond Python.

    python gym.py start          build the practice databases (run this once)
    python gym.py show 7         read question 7
    python gym.py check 7        check your answer in answers/07.sql
    python gym.py hint 7         a nudge in the right direction
    python gym.py solution 7     one correct answer (try first!)
    python gym.py progress       how many you have solved
    python gym.py tables         list every table and column
    python gym.py sql "SELECT status, COUNT(*) FROM orders GROUP BY status"        try any query
    python gym.py sql --legacy "SELECT ORD_NO, ORD_DT, TOT_AMT FROM ORD_HDR"      the same on the old database
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path[:0] = [str(HERE), str(PROJECT / "legacy-db"), str(PROJECT / "core-schema")]
from questions import QUESTIONS  # noqa: E402

DATABASES = {"core": PROJECT / "build" / "meridian_core.db", "legacy": PROJECT / "build" / "meridian_legacy.db"}
ANSWERS = HERE / "answers"
LEVELS = [(1, 10, "Level 1 - reading one table"), (11, 22, "Level 2 - grouping and joining"),
          (23, 32, "Level 3 - CTEs and window functions"), (33, 40, "Level 4 - legacy detective")]


class GymError(Exception):
    """A problem the learner can fix. Shown without a stack trace."""


def run(db: str, sql: str) -> list[tuple]:
    path = DATABASES[db]
    if not path.exists():
        raise GymError("The practice databases are not built yet. Run:  python gym.py start")
    # mode=ro opens the file read-only, so a stray DELETE in an answer cannot damage the data.
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as con:
        try:
            return con.execute(sql).fetchall()
        except sqlite3.Error as err:
            raise GymError(f"SQL error: {err}") from err


def normalise(rows: list[tuple], ordered: bool) -> list[tuple]:
    clean = [tuple(round(v, 2) if isinstance(v, (int, float)) and not isinstance(v, bool) else v for v in row)
             for row in rows]
    return clean if ordered else sorted(clean, key=lambda r: tuple((v is None, str(type(v)), v) for v in r))


def question(number: str) -> dict:
    if not number.isdigit() or not 1 <= int(number) <= len(QUESTIONS):
        raise GymError(f"Pick a question from 1 to {len(QUESTIONS)}.")
    return QUESTIONS[int(number) - 1]


def answer_file(item: dict) -> Path:
    return ANSWERS / f"{item['id']:02d}.sql"


def check(item: dict) -> tuple[bool, str]:
    path = answer_file(item)
    sql = path.read_text().strip() if path.exists() else ""
    if not sql or all(line.strip().startswith("--") or not line.strip() for line in sql.splitlines()):
        return False, f"Write your SQL in {path.relative_to(HERE)} first."
    got, want = run(item["db"], sql), run(item["db"], item["solution"])
    if got and want and len(got[0]) != len(want[0]):
        return False, f"You returned {len(got[0])} column(s). The question asks for {len(want[0])}."
    if len(got) != len(want):
        return False, f"You returned {len(got)} row(s). The right answer has {len(want)}."
    if normalise(got, item["ordered"]) == normalise(want, item["ordered"]):
        return True, "Correct."
    if item["ordered"] and normalise(got, False) == normalise(want, False):
        return False, "Right rows, wrong order. Look at ORDER BY."
    return False, "The number of rows is right but some values differ. Check your filters and rounding."


def show(item: dict) -> None:
    path = answer_file(item)
    ANSWERS.mkdir(exist_ok=True)
    if not path.exists():
        path.write_text(f"-- Question {item['id']}: {item['title']}\n-- {item['prompt']}\n\n")
    print(f"Question {item['id']}: {item['title']}  (database: {item['db']})\n\n{item['prompt']}\n\n"
          f"Write your answer in {path.relative_to(HERE)}, then run:  python gym.py check {item['id']}")


def progress() -> None:
    solved = {i["id"] for i in QUESTIONS if answer_file(i).exists() and check(i)[0]}
    for first, last, name in LEVELS:
        marks = "".join("#" if n in solved else "." for n in range(first, last + 1))
        print(f"{name:<38} [{marks}] {marks.count('#')}/{last - first + 1}")
    print(f"\nSolved {len(solved)} of {len(QUESTIONS)}.")


def tables() -> None:
    for name in DATABASES:
        print(f"\n== {name} database ==")
        for (table,) in run(name, "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY rowid"):
            columns = ", ".join(row[1] for row in run(name, f"PRAGMA table_info({table})"))
            print(f"  {table}({columns})")


def free_query(args: list[str], most: int = 20) -> None:
    """Run what the learner typed and print a small table."""
    db = "legacy" if "--legacy" in args else "core"
    words = [a for a in args if a != "--legacy"]
    if not words:
        raise GymError('Put the query in quotes:  python gym.py sql "SELECT * FROM warehouses"')
    if not DATABASES[db].exists():
        raise GymError("The practice databases are not built yet. Run:  python gym.py start")
    with sqlite3.connect(f"file:{DATABASES[db]}?mode=ro", uri=True) as con:
        try:
            cursor = con.execute(" ".join(words))
            rows, names = cursor.fetchall(), [c[0] for c in cursor.description or []]
        except sqlite3.Error as err:
            raise GymError(f"SQL error: {err}") from err
    text = [["NULL" if v is None else f"{v:,.2f}" if isinstance(v, float) else str(v) for v in row] for row in rows[:most]]
    wide = [max(len(r[i]) for r in [names, *text]) for i in range(len(names))]
    for row in [names, ["-" * w for w in wide], *text]:
        print("  ".join(cell.ljust(w) for cell, w in zip(row, wide, strict=True)).rstrip())
    print(f"({len(rows)} rows)" if len(rows) <= most else f"({len(rows):,} rows, the first {most} are shown)")


def main(argv: list[str]) -> int:
    command, rest = (argv[0], argv[1:]) if argv else ("help", [])
    try:
        if command == "start":
            import build_core
            import make_legacy
            build_core.build(DATABASES["core"])
            make_legacy.build(DATABASES["legacy"])
            print("Both practice databases are ready. Next:  python gym.py show 1")
        elif command == "progress":
            progress()
        elif command == "tables":
            tables()
        elif command == "sql":
            free_query(rest)
        elif command in ("show", "check", "hint", "solution") and rest:
            item = question(rest[0])
            if command == "show":
                show(item)
            elif command == "check":
                ok, message = check(item)
                print(("PASS  " if ok else "NOT YET  ") + message)
                return 0 if ok else 1
            else:
                print(item[command])
        else:
            print(__doc__)
    except GymError as err:
        print(err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
