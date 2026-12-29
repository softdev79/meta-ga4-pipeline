"""The helpers of the labs must work too, or the lab does not."""
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from meridian_ingest.config import DEFAULT_LEGACY
from meridian_ingest.pipeline import run
from meridian_ingest.sources import SqliteLegacy
from meridian_ingest.target import Target

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
import measure  # noqa: E402


def test_the_bookmark_gives_the_same_rows_as_offset():
    results = measure.pages(rows=20_000, size=100, at=(1, 200))
    assert [page for page, *_ in results] == [1, 200]


@pytest.mark.skipif(not DEFAULT_LEGACY.exists(), reason="build the old database first (Module 1)")
def test_a_stream_needs_much_less_memory():
    everything, stream = measure.memory()
    assert stream < everything / 4


@pytest.mark.skipif(not DEFAULT_LEGACY.exists(), reason="build the old database first (Module 1)")
def test_a_repaired_order_and_a_new_day_arrive(tmp_path, monkeypatch):
    legacy = tmp_path / "legacy.db"
    shutil.copy(DEFAULT_LEGACY, legacy)
    monkeypatch.setenv("LEGACY_PATH", str(legacy))
    target = Target(f"sqlite:///{tmp_path}/landing.db")
    run(SqliteLegacy(legacy), target)
    broken = sqlite3.connect(legacy).execute("SELECT ORD_NO FROM ORD_HDR WHERE ORD_DT LIKE '31/02%' ORDER BY ORD_NO").fetchone()[0]
    for words in (["repair", str(broken)], ["day"]):
        subprocess.run([sys.executable, TOOLS / "old_system.py", *words], check=True)
    report = run(SqliteLegacy(legacy), target)
    assert 300 <= report.read <= 301 and report.loaded > 250
    assert str(broken) not in {row[0] for row in target.engine.connect().exec_driver_sql("SELECT source_key FROM quarantine")}
