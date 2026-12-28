"""Load the legacy CSV files into the SQL Server container.

    python make_legacy.py --csv      # 1. create the data
    docker compose up -d             # 2. start SQL Server and wait about 20 seconds
    python load_sqlserver.py         # 3. create the tables and load them
"""
from __future__ import annotations

import csv
import os
import sys
import time
from pathlib import Path

import pymssql

HERE = Path(__file__).resolve().parent
CSV_DIR = HERE.parent / "build" / "legacy_csv"
DATABASE = "MERIDIAN_LEGACY"

DDL = {
    "CUST_MST": "CUST_ID INT, CUST_NM NVARCHAR(120), EMAIL_ID VARCHAR(160), PHONE_NO VARCHAR(20), DOB VARCHAR(10), "
                "CITY VARCHAR(60), PIN_CD VARCHAR(10), CRT_DT VARCHAR(20), STAT_FLG CHAR(1), ROW_VER BIGINT",
    "PROD_MST": "PROD_CD VARCHAR(20), PROD_DESC NVARCHAR(120), CAT_CD VARCHAR(10), UNIT_PRC NVARCHAR(20), "
                "ACTV_FLG CHAR(1), ROW_VER BIGINT",
    "WH_MST": "WH_CD CHAR(3), WH_NM NVARCHAR(80), CITY VARCHAR(60)",
    "ORD_HDR": "ORD_NO INT, CUST_ID INT, ORD_DT VARCHAR(20), ORD_STAT VARCHAR(10), PAY_MODE VARCHAR(12), "
               "TOT_AMT NVARCHAR(20), WH_CD CHAR(3), LST_UPD_DT VARCHAR(20), ROW_VER BIGINT",
    "ORD_DTL": "ORD_NO INT, LINE_NO INT, PROD_CD VARCHAR(20), QTY INT, UNIT_PRC NVARCHAR(20), DISC_PCT INT",
    "INV_STK": "WH_CD CHAR(3), PROD_CD VARCHAR(20), QTY_ON_HAND INT, QTY_RSVD INT, LST_UPD_DT VARCHAR(20), "
               "ROW_VER BIGINT",
}


def password() -> str:
    env_file = HERE / ".env"
    values = dict(line.split("=", 1) for line in env_file.read_text().splitlines()
                  if "=" in line and not line.startswith("#")) if env_file.exists() else {}
    found = os.environ.get("SA_PASSWORD") or values.get("SA_PASSWORD")
    if not found:
        sys.exit("Set SA_PASSWORD in legacy-db/.env first (copy .env.example).")
    return found


def connect(database: str, attempts: int = 30):
    """SQL Server needs time to start, so keep trying for a minute instead of failing at once."""
    for attempt in range(attempts):
        try:
            return pymssql.connect("127.0.0.1", "sa", password(), database, autocommit=True, login_timeout=5)
        except pymssql.OperationalError:
            if attempt == attempts - 1:
                raise
            time.sleep(2)


def main() -> None:
    if not CSV_DIR.exists():
        sys.exit("No CSV files found. Run:  python make_legacy.py --csv")
    with connect("master") as con:
        con.cursor().execute(f"IF DB_ID('{DATABASE}') IS NULL CREATE DATABASE {DATABASE}")
    with connect(DATABASE) as con:
        cur = con.cursor()
        for table, columns in DDL.items():
            cur.execute(f"DROP TABLE IF EXISTS dbo.{table}; CREATE TABLE dbo.{table} ({columns})")
            with open(CSV_DIR / f"{table}.csv", newline="", encoding="utf-8") as fh:
                rows = [tuple(value if value != "" else None for value in row) for row in csv.reader(fh)]
            _insert(cur, table, rows)
            cur.execute(f"SELECT COUNT(*) FROM dbo.{table}")
            print(f"  {table:<9} {cur.fetchone()[0]:>7,} rows")
        cur.execute("CREATE INDEX IX_ORD_HDR_RV ON dbo.ORD_HDR (ROW_VER)")
    print(f"Loaded {DATABASE} on 127.0.0.1:1433")


def _insert(cur, table: str, rows: list[tuple], batch: int = 500) -> None:
    """Send rows in batches. One round trip per row would take minutes instead of seconds."""
    marks = "(" + ",".join(["%s"] * len(rows[0])) + ")"
    for start in range(0, len(rows), batch):
        chunk = rows[start:start + batch]
        cur.execute(f"INSERT INTO dbo.{table} VALUES {','.join([marks] * len(chunk))}",
                    tuple(value for row in chunk for value in row))


if __name__ == "__main__":
    main()
