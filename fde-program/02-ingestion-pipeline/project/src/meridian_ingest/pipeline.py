"""The nightly run: read a batch, check every record, load the good ones, park the bad ones, move the bookmark."""
from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field

from pydantic import BaseModel, ValidationError

from .models import Customer, Order, Product, Stock
from .sources import Source
from .target import Target

log = logging.getLogger("meridian_ingest")

# Parents first: an order can only be checked against customers and products we already know.
ORDER_OF_LOADING: list[tuple[str, type[BaseModel]]] = [
    ("customers", Customer), ("products", Product), ("stock", Stock), ("orders", Order)]
KEY_COLUMNS = {"customers": ["CUST_ID"], "products": ["PROD_CD"], "stock": ["WH_CD", "PROD_CD"], "orders": ["ORD_NO"]}


class TooManyBadRecords(Exception):
    """The data as a whole looks wrong. Stop and ask a person instead of loading half of it."""


@dataclass
class Report:
    run_id: str
    read: int = 0
    loaded: int = 0
    quarantined: int = 0
    by_entity: dict[str, dict[str, int]] = field(default_factory=dict)

    @property
    def bad_rate(self) -> float:
        return self.quarantined / self.read if self.read else 0.0

    def add(self, entity: str, loaded: int, quarantined: int) -> None:
        counts = self.by_entity.setdefault(entity, {"read": 0, "loaded": 0, "quarantined": 0})
        for bucket, amount in (("read", loaded + quarantined), ("loaded", loaded), ("quarantined", quarantined)):
            counts[bucket] += amount
        self.read += loaded + quarantined
        self.loaded += loaded
        self.quarantined += quarantined


def explain(err: ValidationError) -> list[str]:
    """Every reason, in words Harish's team can act on. Not just the first one."""
    reasons = []
    for problem in err.errors():
        where = ".".join(str(part) for part in problem["loc"])
        message = problem["msg"].removeprefix("Value error, ")
        reasons.append(f"{where}: {message}" if where else message)
    return reasons


class Checker:
    """Shape checks (pydantic) plus the checks that need other data (does this customer exist?)."""

    def __init__(self, target: Target):
        self.target = target
        self.customers: set[int] = set()
        self.products: set[str] = set()

    def load_references(self) -> None:
        self.customers = self.target.known("customers", "customer_id")
        self.products = self.target.known("products", "sku")

    def check(self, model: type[BaseModel], row: dict) -> tuple[BaseModel | None, list[str]]:
        record, reasons = None, []
        try:
            record = model.model_validate(row)
        except ValidationError as err:
            reasons = explain(err)
        if model is Order:
            reasons += self.unknown(row)
        return (None, reasons) if reasons else (record, [])

    def unknown(self, row: dict) -> list[str]:
        """Uses the raw values, so an order with a broken date also learns that its customer does not exist."""
        reasons = [] if row["CUST_ID"] in self.customers else [f"CUST_ID: customer {row['CUST_ID']} does not exist"]
        return reasons + [f"lines.{line['LINE_NO']}.PROD_CD: product {line['PROD_CD']!r} does not exist"
                          for line in row["lines"] if line["PROD_CD"] not in self.products]


def run(source: Source, target: Target, *, batch_size: int = 500, max_bad_rate: float = 0.05,
        min_sample: int = 200, run_id: str | None = None, after_batch=lambda entity, number: None) -> Report:
    """Run once. Safe to call again at any time, including after a crash half-way through.

    `after_batch` is a hook that tests use to "pull the plug" at an exact moment.
    """
    report = Report(run_id or uuid.uuid4().hex[:12])
    target.start_run(report.run_id)
    log.info("run started", extra={"run_id": report.run_id, "batch_size": batch_size})
    checker = Checker(target)
    try:
        for entity, model in ORDER_OF_LOADING:
            if entity == "orders":
                checker.load_references()
            start = target.checkpoint(entity)
            for number, rows in enumerate(source.stream(entity, after=start, size=batch_size), start=1):
                good, rejected = [], []
                for row in rows:
                    record, reasons = checker.check(model, row)
                    key = "/".join(str(row[column]) for column in KEY_COLUMNS[entity])
                    if record:
                        good.append((key, record))
                    else:
                        rejected.append((key, reasons, row))

                with target.transaction() as con:  # data + quarantine + bookmark: all or nothing
                    target.upsert(con, entity, [record.model_dump(exclude={"lines"}) for _, record in good])
                    if entity == "orders":
                        target.replace_lines(con, [record for _, record in good])
                    target.quarantine(con, entity, report.run_id, rejected, [key for key, _ in good])
                    target.save_checkpoint(con, entity, rows[-1]["ROW_VER"])

                report.add(entity, len(good), len(rejected))
                log.info("batch loaded", extra={"run_id": report.run_id, "entity": entity, "batch": number,
                                                "loaded": len(good), "quarantined": len(rejected), "row_ver": rows[-1]["ROW_VER"]})
                after_batch(entity, number)
                if report.read >= min_sample and report.bad_rate > max_bad_rate:
                    raise TooManyBadRecords(f"{report.bad_rate:.1%} of {report.read} records are bad (limit {max_bad_rate:.1%})")
    except Exception as err:
        target.finish_run(report.run_id, "failed", _counts(report), note=f"{type(err).__name__}: {err}"[:500])
        log.error("run failed", extra={"run_id": report.run_id, "error": str(err)})
        raise
    target.finish_run(report.run_id, "succeeded", _counts(report))
    log.info("run finished", extra={"run_id": report.run_id, **_counts(report)})
    return report


def replay(target: Target) -> Report:
    """Check the parked records again, after *you* repaired a rule.

    The bookmark has already passed these rows, so a normal run never looks at them again. A record that is
    repaired in the old system needs no replay: it gets a new ROW_VER and comes back by itself.
    """
    report = Report(uuid.uuid4().hex[:12])
    target.start_run(report.run_id)
    checker = Checker(target)
    models = dict(ORDER_OF_LOADING)
    with target.transaction() as con:
        for entity, _ in ORDER_OF_LOADING:
            if entity == "orders":
                checker.load_references()
            good, rejected = [], []
            for key, row in target.parked(con, entity):
                record, reasons = checker.check(models[entity], row)
                if record:
                    good.append((key, record))
                else:
                    rejected.append((key, reasons, row))
            target.upsert(con, entity, [record.model_dump(exclude={"lines"}) for _, record in good])
            if entity == "orders":
                target.replace_lines(con, [record for _, record in good])
            target.quarantine(con, entity, report.run_id, rejected, [key for key, _ in good])
            if good or rejected:
                report.add(entity, len(good), len(rejected))
    target.finish_run(report.run_id, "replayed", _counts(report))
    return report


def _counts(report: Report) -> dict[str, int]:
    return {"read": report.read, "loaded": report.loaded, "quarantined": report.quarantined}
