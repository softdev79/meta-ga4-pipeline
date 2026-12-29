"""The whole pipeline against the real legacy file, and (when you ask for it) real database servers.

    pytest                                              # SQLite only, always works
    TEST_POSTGRES_URL=postgresql+psycopg://... pytest   # also load into PostgreSQL
    LEGACY_PASSWORD=... TEST_SQLSERVER=1 pytest         # also read from the SQL Server container
"""
import json
import os

import pytest
from sqlalchemy import text

from meridian_ingest.config import DEFAULT_LEGACY
from meridian_ingest.pipeline import run
from meridian_ingest.sources import SqliteLegacy, SqlServerLegacy
from meridian_ingest.target import TABLES, Target

pytestmark = pytest.mark.skipif(not DEFAULT_LEGACY.exists(), reason="build the legacy data first: python make_legacy.py in Module 1")


def check_against_truth(source, target):
    truth = json.loads(DEFAULT_LEGACY.with_name("legacy_truth.json").read_text())
    expected = {str(bad["order_id"]) for bad in truth["bad_orders"]}
    report = run(source, target)
    with target.engine.connect() as con:
        caught = set(con.execute(text("SELECT source_key FROM quarantine")).scalars())
        loaded = con.execute(text("SELECT COUNT(*) FROM orders")).scalar()
    assert caught == expected
    assert loaded == truth["rows"]["ORD_HDR"] - len(expected)
    assert run(source, target).read == 0, "a second run must find nothing new"
    return report


def test_sqlite_to_sqlite(target):
    check_against_truth(SqliteLegacy(DEFAULT_LEGACY), target)


@pytest.mark.skipif("TEST_POSTGRES_URL" not in os.environ, reason="set TEST_POSTGRES_URL to run")
def test_sqlite_to_postgres():
    target = Target(os.environ["TEST_POSTGRES_URL"])
    with target.transaction() as con:
        for line in TABLES.split(";"):
            if line.strip():
                con.execute(text(f"TRUNCATE {line.split('EXISTS')[1].split()[0]}"))
    check_against_truth(SqliteLegacy(DEFAULT_LEGACY), target)


@pytest.mark.skipif("TEST_SQLSERVER" not in os.environ, reason="set TEST_SQLSERVER=1 and LEGACY_PASSWORD to run")
def test_sql_server_to_sqlite(target):
    source = SqlServerLegacy("127.0.0.1", "svc_meridian_ingest", os.environ["LEGACY_PASSWORD"])
    check_against_truth(source, target)
