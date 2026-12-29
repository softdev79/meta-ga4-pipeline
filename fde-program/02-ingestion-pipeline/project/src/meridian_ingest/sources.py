"""Read the legacy database in small batches, in a way that can stop and carry on.

We page by ROW_VER, a number that only goes up ("keyset pagination"):

    ... WHERE ROW_VER > :last_one_seen ORDER BY ROW_VER  (take 500)

Not OFFSET 500, OFFSET 1000 ...: the database would re-read every skipped row each time, and rows
changing during the run would shift the pages, so some would be read twice and some never.
"""
from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Protocol

from .retry import TransientError, with_retries

VIEWS = {"customers": "v_customer", "products": "v_product", "stock": "v_stock", "orders": "v_order"}


class Source(Protocol):
    def batch(self, entity: str, after: int, size: int) -> list[dict]: ...
    def stream(self, entity: str, after: int = 0, size: int = 500) -> Iterator[list[dict]]: ...


class _Base:
    def batch(self, entity: str, after: int, size: int) -> list[dict]:
        rows = with_retries(lambda: self._page(VIEWS[entity], after, size))
        if entity == "orders" and rows:
            lines: dict[int, list[dict]] = {row["ORD_NO"]: [] for row in rows}
            for line in with_retries(lambda: self._lines(list(lines))):
                lines[line["ORD_NO"]].append(line)
            for row in rows:
                row["lines"] = lines[row["ORD_NO"]]
        return rows

    def stream(self, entity: str, after: int = 0, size: int = 500) -> Iterator[list[dict]]:
        """Yield batches until there are no more. Only one batch is ever in memory."""
        while rows := self.batch(entity, after, size):
            yield rows
            after = rows[-1]["ROW_VER"]


class SqliteLegacy(_Base):
    def __init__(self, path: str | Path):
        if not Path(path).exists():
            raise FileNotFoundError(f"{path} not found. Build it with: python make_legacy.py (Module 1, legacy-db)")
        self.con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        self.con.row_factory = sqlite3.Row

    def _query(self, sql: str, args: list) -> list[dict]:
        try:
            return [dict(row) for row in self.con.execute(sql, args)]
        except sqlite3.OperationalError as err:
            raise TransientError(str(err)) from err

    def _page(self, view: str, after: int, size: int) -> list[dict]:
        return self._query(f"SELECT * FROM {view} WHERE ROW_VER > ? ORDER BY ROW_VER LIMIT ?", [after, size])

    def _lines(self, orders: list[int]) -> list[dict]:
        marks = ",".join("?" * len(orders))
        return self._query(f"SELECT * FROM v_order_line WHERE ORD_NO IN ({marks}) ORDER BY ORD_NO, LINE_NO", orders)


class SqlServerLegacy(_Base):
    """The real thing: SQL Server through the least-privilege login from Module 1."""

    def __init__(self, host: str, user: str, password: str, database: str = "MERIDIAN_LEGACY", port: int = 1433):
        self.settings = dict(server=host, user=user, password=password, database=database, port=str(port),
                             as_dict=True, login_timeout=5, timeout=60)
        self.con = None

    def _query(self, sql: str, args: list) -> list[dict]:
        import pymssql
        try:
            self.con = self.con or pymssql.connect(**self.settings)
            with self.con.cursor() as cur:
                cur.execute(sql, tuple(args))
                return cur.fetchall()
        except (pymssql.OperationalError, pymssql.InterfaceError) as err:
            self.con = None  # next attempt opens a fresh connection
            if "18456" in str(err):  # SQL Server's "login failed". Retrying a wrong password only gets the account locked.
                raise PermissionError(f"SQL Server refused the login for {self.settings['user']!r}. Check LEGACY_PASSWORD.") from None
            raise TransientError(str(err)) from err

    def _page(self, view: str, after: int, size: int) -> list[dict]:
        return self._query(f"SELECT TOP ({int(size)}) * FROM fde.{view} WHERE ROW_VER > %s ORDER BY ROW_VER", [after])

    def _lines(self, orders: list[int]) -> list[dict]:
        marks = ",".join(["%s"] * len(orders))
        return self._query(f"SELECT * FROM fde.v_order_line WHERE ORD_NO IN ({marks}) ORDER BY ORD_NO, LINE_NO", orders)
