"""The scripts must do the right thing on a bad day: a damaged file, a full folder, two jobs at the same time."""
import gzip
import sqlite3
import subprocess
import sys

import pytest

from conftest import ROOT, needs

pytestmark = needs("sqlite3", "gzip", "flock", "awk")


@pytest.fixture
def shop(tmp_path):
    path = tmp_path / "my shop.db"  # a name with a space, on purpose
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, paise INTEGER)")
        db.executemany("INSERT INTO orders (paise) VALUES (?)", [(n * 100,) for n in range(500)])
        db.execute('CREATE TABLE "gift cards" AS SELECT 7 AS n')
    return path


def backups(folder):
    return sorted(folder.glob("backup-*.gz"))


def test_a_backup_can_be_restored(run, shop, tmp_path):
    made = run("ops-kit/backup.sh", "run", "--db", shop, "--to", tmp_path / "b")
    assert made.returncode == 0 and "501 rows" in made.stderr
    [file] = backups(tmp_path / "b")
    result = run("ops-kit/backup.sh", "restore", file, "--db", tmp_path / "new.db")
    assert result.stdout == "gift cards 1\norders 500\n"
    assert file.stat().st_mode & 0o077 == 0, "a backup holds customer data: only its owner may read it"


def test_a_damaged_backup_is_never_restored(run, shop, tmp_path):
    run("ops-kit/backup.sh", "run", "--db", shop, "--to", tmp_path / "b")
    [file] = backups(tmp_path / "b")
    file.write_bytes(file.read_bytes()[:-20])
    assert "DAMAGED" in run("ops-kit/backup.sh", "list", "--to", tmp_path / "b").stdout
    assert run("ops-kit/backup.sh", "restore", file, "--db", tmp_path / "new.db").returncode == 1
    assert not (tmp_path / "new.db").exists()


def test_restore_never_overwrites(run, shop, tmp_path):
    run("ops-kit/backup.sh", "run", "--db", shop, "--to", tmp_path / "b")
    result = run("ops-kit/backup.sh", "restore", backups(tmp_path / "b")[0], "--db", shop)
    assert result.returncode == 1 and "exists already" in result.stderr


def test_a_failed_backup_leaves_the_old_ones_alone(run, shop, tmp_path):
    folder = tmp_path / "b"
    folder.mkdir()
    for day in range(1, 6):
        with gzip.open(folder / f"backup-2026110{day}T010000Z.db.gz", "wb") as f:
            f.write(b"old")
    assert run("ops-kit/backup.sh", "run", "--db", tmp_path / "missing.db", "--to", folder, "--keep", 2).returncode == 1
    assert len(backups(folder)) == 5
    assert run("ops-kit/backup.sh", "run", "--db", shop, "--to", folder, "--keep", 2).returncode == 0
    assert len(backups(folder)) == 2, "after a good backup, the old ones go"
    assert not list(folder.glob(".work-*")), "no half finished work stays behind"


def test_two_backups_do_not_meet(run, shop, tmp_path):
    folder = tmp_path / "b"
    folder.mkdir()
    holder = subprocess.Popen(["flock", str(folder / "backup.lock"), "sleep", "5"])
    try:
        for _ in range(50):
            if (folder / "backup.lock").exists():
                break
        result = run("ops-kit/backup.sh", "run", "--db", shop, "--to", folder)
        assert result.returncode == 1 and "already running" in result.stderr
    finally:
        holder.kill()


def test_the_log_report_finds_the_story(run, tmp_path):
    log = tmp_path / "access.log"
    subprocess.run([sys.executable, str(ROOT / "make_logs.py"), str(log)], check=True, capture_output=True)
    text = run("ops-kit/logreport.sh", log).stdout
    assert "24385 requests, 210 server errors (0.86%)" in text
    assert "203.0.113.77   AND THEN GOT IN" in text
    assert "14:13" in text


def test_the_log_report_survives_a_very_long_list(run, tmp_path):
    # "sort | head" ends early, and with pipefail that stopped the whole report. This happened on a real server.
    log = tmp_path / "many.log"
    log.write_text("".join(f'10.{n >> 8}.{n & 255}.1 - - [27/Nov/2026:14:0{n % 9}:00 +0530] "GET /api/p{n}x HTTP/1.1" {500 if n % 5 == 0 else 200} 9 "-" "x" 0.020\n' for n in range(20_000)))
    result = run("ops-kit/logreport.sh", log)
    assert result.returncode == 0 and "Somebody guesses passwords?" in result.stdout, result.stderr


def test_health_says_what_is_wrong(run, tmp_path):
    result = run("ops-kit/health.sh", "--url", "http://127.0.0.1:9/readyz", "--disk", 101, "--backups", tmp_path)
    assert result.returncode == 1
    assert "BAD   url" in result.stdout and "BAD   backup    no backup in the last 26 hours" in result.stdout
    assert "ok    memory" in result.stdout


@needs("shellcheck")
def test_shellcheck_finds_nothing():
    scripts = [*ROOT.glob("ops-kit/*.sh"), *ROOT.glob("*/*.sh")]
    result = subprocess.run(["shellcheck", "-x", *map(str, sorted(set(scripts)))], capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 0, result.stdout
