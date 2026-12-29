"""Shared test helpers. Tests build tiny in-memory data, so they need no database and finish in seconds."""
from __future__ import annotations

import copy

import pytest

from meridian_ingest.target import Target


class FakeSource:
    """A stand-in for the legacy database: same two methods, but we control every row."""

    def __init__(self, **entities: list[dict]):
        self.rows = {name: sorted(rows, key=lambda r: r["ROW_VER"]) for name, rows in entities.items()}
        self.calls = 0

    def batch(self, entity, after, size):
        self.calls += 1
        return copy.deepcopy([r for r in self.rows.get(entity, []) if r["ROW_VER"] > after][:size])

    def stream(self, entity, after=0, size=500):
        while rows := self.batch(entity, after, size):
            yield rows
            after = rows[-1]["ROW_VER"]


def customer(n: int, ver: int | None = None, **changes) -> dict:
    return {"CUST_ID": n, "CITY": "Pune", "PIN_AREA": "411xxx", "STAT_FLG": "Y", "ROW_VER": ver or n,
            "EMAIL_MASKED": "a***@example.com", **changes}


def product(code: str, ver: int, **changes) -> dict:
    return {"PROD_CD": code, "PROD_DESC": "Steel Kettle", "CAT_CD": "KITC", "UNIT_PRC": "1299.00", "ACTV_FLG": "Y",
            "ROW_VER": ver, **changes}


def order(n: int, ver: int | None = None, **changes) -> dict:
    """A correct order: 2 kettles at 1,299.00 with 10% off = 2,338.20."""
    return {"ORD_NO": n, "CUST_ID": 1, "ORD_DT": "2026-11-02 14:05:00", "ORD_STAT": "NEW", "PAY_MODE": "UPI",
            "TOT_AMT": "2338.20", "WH_CD": "BLR", "LST_UPD_DT": "2026-11-02 14:05:00", "ROW_VER": ver or n,
            "lines": [{"ORD_NO": n, "LINE_NO": 1, "PROD_CD": "SKU1", "QTY": 2, "UNIT_PRC": "1299.00", "DISC_PCT": 10}],
            **changes}


@pytest.fixture
def target(tmp_path) -> Target:
    return Target(f"sqlite:///{tmp_path}/landing.db")


@pytest.fixture
def small_world() -> dict:
    return {"customers": [customer(1), customer(2)], "products": [product("SKU1", 1)], "stock": [],
            "orders": [order(n) for n in range(1, 11)]}
