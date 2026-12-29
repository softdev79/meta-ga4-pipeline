"""Play the people who work with the old system, so that your pipeline has something to find.

    python tools/old_system.py repair 100167     somebody in Bhiwandi corrects the date of one order
    python tools/old_system.py day               a day passes: 300 orders get a new status
    python tools/old_system.py scanner           Bhiwandi gets a new scanner, and it writes dates in its own style
    python tools/old_system.py reset             build the old database again, with all its mistakes
"""
from __future__ import annotations

import random
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from meridian_ingest.config import Settings  # noqa: E402

MAKE = Path(__file__).resolve().parents[3] / "01-fde-launchpad" / "project" / "legacy-db" / "make_legacy.py"


def change(con: sqlite3.Connection, order: int, column: str, value: str) -> None:
    """The old system gives every change a new, higher number. That number is our bookmark."""
    changed = con.execute(f"UPDATE ORD_HDR SET {column} = ?, ROW_VER = (SELECT MAX(ROW_VER) + 1 FROM ORD_HDR) WHERE ORD_NO = ?", (value, order))
    if changed.rowcount == 0:
        sys.exit(f"There is no order {order}.")


def main(argv: list[str]) -> int:
    path = Settings().legacy_path
    if argv == ["reset"]:
        return subprocess.call([sys.executable, str(MAKE)])
    if not Path(path).exists():
        sys.exit(f"{path} does not exist. Run: python tools/old_system.py reset")
    with sqlite3.connect(path) as con:
        if len(argv) == 2 and argv[0] == "repair":
            change(con, int(argv[1]), "ORD_DT", "2026-08-23 10:00:00")
            print(f"Order {argv[1]} has a readable date now.")
        elif argv == ["day"]:
            waiting = [row[0] for row in con.execute("SELECT ORD_NO FROM ORD_HDR WHERE TRIM(ORD_STAT) NOT IN ('D', 'DLV', 'DELIVERED') ORDER BY ORD_NO")]
            for order in random.sample(waiting, min(300, len(waiting))):
                change(con, order, "ORD_STAT", "DLV")
            print(f"{min(300, len(waiting))} orders were delivered today.")
        elif argv == ["scanner"]:
            readable = [row for row in con.execute("SELECT ORD_NO, ORD_DT FROM ORD_HDR WHERE WH_CD = 'BHI' ORDER BY ORD_NO DESC")
                        if re.match(r"\d{4}-\d\d-\d\d \d\d:\d\d", row[1])]
            for order, moment in readable[:250]:
                change(con, order, "ORD_DT", moment[:16].replace("-", "."))           # 2026-11-20 14:05:00 -> 2026.11.20 14:05
            print(f"The new scanner in Bhiwandi has touched {len(readable[:250])} orders.")
        else:
            sys.exit(__doc__)
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
