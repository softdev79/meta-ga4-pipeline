"""The reference solution of the module project has to keep its own promises."""
import sys
from pathlib import Path

from sqlalchemy import text

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "solution"))
import warehouse_sheet as sheet  # noqa: E402


def test_the_sheet_of_bhiwandi(target):
    first = sheet.load(HERE / "samples" / "warehouse-sheet.csv", target)
    second = sheet.load(HERE / "samples" / "warehouse-sheet.csv", target)
    assert (first.read, first.quarantined) == (634, 40) == (second.read, second.quarantined)
    with target.engine.connect() as con:
        stored, spellings = con.execute(text("SELECT COUNT(*), COUNT(DISTINCT warehouse) FROM warehouse_sheet")).one()
        parked, phones = con.execute(text("SELECT COUNT(*), SUM(payload LIKE '%00000%') FROM quarantine")).one()
    assert stored + parked == 620 and spellings == 3 and phones == 0


def test_a_day_is_never_guessed():
    assert sheet.parse_day("03/04/2026").month == 4      # Bhiwandi writes the day first, we asked
    for nonsense in ("31/02/2026", "", "tomorrow", "2026/11/20"):
        try:
            sheet.parse_day(nonsense)
        except ValueError as err:
            assert "unreadable date" in str(err)
        else:
            raise AssertionError(nonsense)
