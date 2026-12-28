"""Apply 01_least_privilege.sql, then prove it works by trying to break it.

    python apply_access.py

A permission you have not tested is a hope, not a control. The second half of this script
logs in as the service account and tries things it must NOT be able to do.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import pymssql

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "legacy-db"))
from load_sqlserver import DATABASE, connect  # noqa: E402


def ingest_password() -> str:
    env_file = HERE.parent / "legacy-db" / ".env"
    for line in env_file.read_text().splitlines() if env_file.exists() else []:
        if line.startswith("INGEST_PASSWORD=") and line.split("=", 1)[1]:
            return line.split("=", 1)[1]
    return os.environ.get("INGEST_PASSWORD") or sys.exit("Set INGEST_PASSWORD in legacy-db/.env first.")


def apply(secret: str) -> None:
    script = (HERE / "01_least_privilege.sql").read_text().replace("$(INGEST_PASSWORD)", secret.replace("'", "''"))
    with connect(DATABASE) as con:
        for batch in re.split(r"^\s*GO\s*$", script, flags=re.MULTILINE):  # GO separates batches; it is not SQL
            if batch.strip():
                con.cursor().execute(batch)


def attempt(cur, sql: str) -> tuple[bool, str]:
    try:
        cur.execute(sql)
        return True, str(cur.fetchone())[:70] if cur.description else "done"
    except pymssql.Error as err:
        return False, str(err.args[-1] if err.args else err)[:70]


def verify(secret: str) -> bool:
    tests = [  # (what we try, the SQL, should it work?)
        ("read the safe order view", "SELECT COUNT(*) FROM fde.v_order", True),
        ("read a masked customer", "SELECT TOP 1 CUST_ID, EMAIL_MASKED, PIN_AREA FROM fde.v_customer ORDER BY CUST_ID", True),
        ("read the raw customer table", "SELECT TOP 1 * FROM dbo.CUST_MST", False),
        ("get one contact, with a reason", "EXEC fde.usp_customer_contact 42, N'Ticket 1187: parcel lost, call customer'", True),
        ("get a contact, no reason", "EXEC fde.usp_customer_contact 42, N''", False),
        ("read the audit log", "SELECT TOP 1 * FROM fde.pii_access_log", False),
        ("wipe the audit log", "DELETE FROM fde.pii_access_log", False),
        ("change an order", "UPDATE dbo.ORD_HDR SET ORD_STAT = 'X' WHERE ORD_NO = 100001", False),
        ("delete stock through the view", "DELETE FROM fde.v_stock", False),
        ("create a table", "CREATE TABLE dbo.oops (id INT)", False),
    ]
    good = True
    with pymssql.connect("127.0.0.1", "svc_meridian_ingest", secret, DATABASE, autocommit=True) as con:
        for name, sql, expected in tests:
            worked, detail = attempt(con.cursor(), sql)
            ok = worked == expected
            good &= ok
            print(f"{'PASS' if ok else 'FAIL'}  {name:<32} {'allowed' if worked else 'blocked'}  {detail}")
    with connect(DATABASE) as con:  # as the administrator: the access left a trace
        worked, detail = attempt(con.cursor(), "SELECT TOP 1 read_by, cust_id, reason FROM fde.pii_access_log ORDER BY log_id DESC")
        print(f"\nLast entry in the audit log: {detail}")
    return good and worked


if __name__ == "__main__":
    password = ingest_password()
    apply(password)
    print("Access rules applied. Now trying to break them as svc_meridian_ingest:\n")
    sys.exit(0 if verify(password) else 1)
