"""One way to solve the project: load the sheet that Bhiwandi writes by hand.

    python solution/warehouse_sheet.py samples/warehouse-sheet.csv

It uses the same ideas as the nightly run: a closed list of rules, all reasons at once, one transaction, an upsert.
"""
from __future__ import annotations

import csv
import sys
from collections.abc import Iterator
from datetime import date, datetime
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, Field, ValidationError
from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from meridian_ingest.config import Settings  # noqa: E402
from meridian_ingest.normalise import parse_paise  # noqa: E402
from meridian_ingest.pipeline import Report, explain  # noqa: E402
from meridian_ingest.target import Target, now  # noqa: E402

# Asked on the telephone: Bhiwandi always writes the day first. Without this answer 03/04 would be a guess.
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%y")
WAREHOUSE = {"BHI": "BHI", "BHIW": "BHI", "BHIWANDI": "BHI", "BLR": "BLR", "GGN": "GGN"}
TABLE = """CREATE TABLE IF NOT EXISTS warehouse_sheet (order_no INTEGER PRIMARY KEY, order_date TEXT NOT NULL,
    warehouse TEXT NOT NULL, amount_paise INTEGER NOT NULL, state TEXT NOT NULL, loaded_at TEXT NOT NULL)"""


def parse_day(value: str) -> date:
    for pattern in DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), pattern).date()
        except ValueError:
            continue
    raise ValueError(f"unreadable date {value!r}")


def parse_warehouse(value: str) -> str:
    try:
        return WAREHOUSE[value.strip().upper()]
    except KeyError:
        raise ValueError(f"unknown warehouse {value!r}") from None


class SheetRow(BaseModel):
    """The telephone number is not here on purpose. Nobody asked for it, so we do not store it."""
    order_no: int = Field(gt=0)
    order_date: Annotated[date, BeforeValidator(parse_day)]
    warehouse: Annotated[str, BeforeValidator(parse_warehouse)]
    amount: Annotated[int, BeforeValidator(parse_paise)] = Field(gt=0)
    state: Literal["waiting", "packed", "shipped", "cancelled"]


def read(path: Path, size: int = 200) -> Iterator[list[dict]]:
    """The sheet is small today. It costs nothing to read it as a stream, and then it may grow."""
    with path.open(newline="", encoding="utf-8-sig") as handle:   # -sig: Excel likes to put an invisible mark at the start
        batch: list[dict] = []
        for row in csv.DictReader(handle):
            batch.append(row)
            if len(batch) == size:
                yield batch
                batch = []
        if batch:
            yield batch


def load(path: Path, target: Target) -> Report:
    report = Report(f"sheet-{now()}")
    with target.transaction() as con:
        con.execute(text(TABLE))
    for rows in read(path):
        good, bad = [], []
        for row in rows:
            private = {**row, "customer_phone": "(removed)"}     # the parked copy must not keep it either
            try:
                good.append(SheetRow.model_validate(row))
            except ValidationError as err:
                bad.append((row["order_no"], explain(err), private))
        with target.transaction() as con:
            if good:
                con.execute(text("INSERT INTO warehouse_sheet VALUES (:order_no, :order_date, :warehouse, :amount, :state, :now) "
                                 "ON CONFLICT (order_no) DO UPDATE SET order_date = excluded.order_date, warehouse = excluded.warehouse, "
                                 "amount_paise = excluded.amount_paise, state = excluded.state, loaded_at = excluded.loaded_at"),
                            [{**row.model_dump(), "order_date": row.order_date.isoformat(), "now": now()} for row in good])
            target.quarantine(con, "warehouse_sheet", report.run_id, bad, [str(row.order_no) for row in good])
        report.add("warehouse_sheet", len(good), len(bad))
    return report


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    settings = Settings()
    landing = Target(settings.target_url)
    result = load(Path(sys.argv[1]), landing)
    with landing.engine.connect() as con:
        stored = con.execute(text("SELECT COUNT(*) FROM warehouse_sheet")).scalar()
        parked = con.execute(text("SELECT COUNT(*) FROM quarantine WHERE entity = 'warehouse_sheet'")).scalar()
        waiting = con.execute(text("SELECT warehouse, COUNT(*) FROM warehouse_sheet WHERE state = 'waiting' GROUP BY 1 ORDER BY 1")).all()
    print(f"{result.read} rows read, {result.loaded} good, {result.quarantined} bad")
    print(f"{stored} orders stored, {parked} orders parked")
    print("waiting parcels: " + ", ".join(f"{name} {count}" for name, count in waiting))
