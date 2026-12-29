"""Command line. Run `python -m meridian_ingest --help`."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from sqlalchemy import text

from . import logs
from .config import DEFAULT_LEGACY, Settings
from .pipeline import TooManyBadRecords, replay, run
from .sources import VIEWS
from .target import Target


def table(rows: list[dict]) -> str:
    if not rows:
        return "(nothing)"
    columns = list(rows[0])
    widths = {c: max(len(c), *(len(str(r[c])) for r in rows)) for c in columns}
    line = lambda values: "  ".join(str(v).ljust(widths[c]) for c, v in zip(columns, values)).rstrip()
    return "\n".join([line(columns), line("-" * widths[c] for c in columns), *(line(r.values()) for r in rows)])


def cmd_run(settings: Settings, args) -> int:
    target = Target(settings.target_url)
    try:
        report = run(settings.open_source(), target, batch_size=settings.batch_size, max_bad_rate=settings.max_bad_rate)
    except TooManyBadRecords as err:
        print(f"STOPPED: {err}\nNothing is lost. Look at `python -m meridian_ingest quarantine`, talk to the data owner, then run again.")
        return 2
    print(table([{"entity": name, **counts} for name, counts in report.by_entity.items()]) if report.read else "Nothing new since the last run.")
    return 0


def cmd_replay(settings: Settings, args) -> int:
    report = replay(Target(settings.target_url))
    print(f"{report.read} parked records checked again: {report.loaded} are good now, {report.quarantined} stay parked.")
    return 0


def cmd_status(settings: Settings, args) -> int:
    with Target(settings.target_url).engine.connect() as con:
        counts = [{"table": t, "rows": con.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()}
                  for t in ("customers", "products", "stock", "orders", "order_lines", "quarantine")]
        runs = [dict(r._mapping) for r in con.execute(text(
            "SELECT run_id, started_at, status, records_read, records_loaded, records_quarantined FROM runs ORDER BY started_at DESC LIMIT 5"))]
    print(table(counts), "\nLast runs", table(runs), sep="\n")
    return 0


def cmd_quarantine(settings: Settings, args) -> int:
    with Target(settings.target_url).engine.connect() as con:
        rows = con.execute(text("SELECT entity, source_key, reasons FROM quarantine ORDER BY entity, source_key")).all()
    kinds = Counter(classify(reason) for _, _, reasons in rows for reason in json.loads(reasons))
    print(table([{"problem": kind, "times": times} for kind, times in kinds.most_common()]))
    print(f"\n{len(rows)} records are waiting. First {min(args.limit, len(rows))}:")
    for entity, key, reasons in rows[:args.limit]:
        print(f"  {entity} {key}: {'; '.join(json.loads(reasons))}")
    return 0


def classify(reason: str) -> str:
    for needle, name in (("unreadable date", "bad date"), ("does not match lines", "total does not match lines"),
                         ("customer", "unknown customer"), ("product", "unknown product"), ("QTY", "bad quantity")):
        if needle in reason:
            return name
    return "other"


def cmd_verify(settings: Settings, args) -> int:
    """Compare what we quarantined with the known answer that make_legacy.py wrote. Trust, but verify."""
    truth = json.loads(Path(args.truth).read_text())
    expected = {str(bad["order_id"]) for bad in truth["bad_orders"]}
    with Target(settings.target_url).engine.connect() as con:
        caught = set(con.execute(text("SELECT source_key FROM quarantine WHERE entity = 'orders'")).scalars())
        loaded = con.execute(text("SELECT COUNT(*) FROM orders")).scalar()
        total = con.execute(text("SELECT COUNT(*) FROM orders o WHERE total_paise <> (SELECT "
                                 "SUM(ROUND(quantity * unit_price_paise * (100 - discount_pct) / 100.0)) FROM order_lines l "
                                 "WHERE l.order_id = o.order_id) ")).scalar()
    checks = [("every broken order was caught", not expected - caught), ("no good order was rejected", not caught - expected),
              ("loaded + quarantined = all orders", loaded + len(caught) == truth["rows"]["ORD_HDR"]),
              ("order totals agree with their lines", total == 0)]
    for name, passed in checks:
        print(("PASS  " if passed else "FAIL  ") + name)
    return 0 if all(passed for _, passed in checks) else 1


def cmd_export(settings: Settings, args) -> int:
    from .export import export, upload
    folder = Path(args.out)
    for entity in args.entity or list(VIEWS):
        manifest = export(settings.open_source(), entity, folder, args.batch_size)
        print(f"{entity}: {manifest['rows']} rows, {manifest['bytes']:,} bytes, sha256 {manifest['sha256'][:12]}...")
        if args.bucket:
            for key in upload(folder, entity, args.bucket, args.day):
                print(f"  uploaded s3://{args.bucket}/{key}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="meridian_ingest", description=__doc__)
    parser.add_argument("--log-level", default="WARNING", help="INFO shows one line per batch")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("run", help="load everything that changed since the last run").set_defaults(go=cmd_run)
    commands.add_parser("status", help="row counts and the last five runs").set_defaults(go=cmd_status)
    commands.add_parser("replay", help="check the parked records again, after you repaired a rule").set_defaults(go=cmd_replay)
    quarantine = commands.add_parser("quarantine", help="which records were refused, and why")
    quarantine.add_argument("--limit", type=int, default=5)
    quarantine.set_defaults(go=cmd_quarantine)
    verify = commands.add_parser("verify", help="check the result against the known answer")
    verify.add_argument("--truth", default=str(DEFAULT_LEGACY.with_name("legacy_truth.json")))
    verify.set_defaults(go=cmd_verify)
    export = commands.add_parser("export", help="stream entities to compressed files, and to S3 with --bucket")
    export.add_argument("entity", nargs="*", choices=[[], *VIEWS])
    export.add_argument("--out", default="exports")
    export.add_argument("--batch-size", type=int, default=1000)
    export.add_argument("--bucket")
    export.add_argument("--day", default=date.today().isoformat())
    export.set_defaults(go=cmd_export)

    args = parser.parse_args(argv)
    logs.setup(args.log_level.upper())
    return args.go(Settings(), args)


if __name__ == "__main__":
    sys.exit(main())
