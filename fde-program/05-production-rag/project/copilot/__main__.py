"""Command line:  python -m copilot ingest | ask | eval | compare | tune | review | serve"""
from __future__ import annotations

import argparse
import sys
from dataclasses import replace

from . import evals
from .config import Settings
from .pipeline import create, ingest
from .traces import review


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="copilot", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("ingest", help="read the policies and build the search index")
    p.add_argument("--cut", choices=["clause", "section", "words"], default="clause")
    p = commands.add_parser("ask", help="ask one question")
    p.add_argument("question")
    p.add_argument("--role", default="support")
    p.add_argument("--explain", action="store_true", help="show what search found")
    p = commands.add_parser("eval", help="run the golden questions; fails when quality is below evals/thresholds.json")
    p.add_argument("--split", choices=["all", "dev", "test"], default="all")
    p.add_argument("--failures", action="store_true", help="list every question that went wrong")
    p = commands.add_parser("compare", help="compare ways of cutting and searching")
    p.add_argument("--split", choices=["all", "dev", "test"], default="dev")
    commands.add_parser("tune", help="find the best evidence limit on the dev questions")
    p = commands.add_parser("review", help="the weekly report from real questions")
    p.add_argument("--days", type=float, default=7)
    p = commands.add_parser("serve", help="start the web service")
    p.add_argument("--port", type=int, default=8100)
    p.add_argument("--host", default="127.0.0.1", help="0.0.0.0 inside a container (Module 10)")
    args = parser.parse_args(argv)
    settings = Settings()

    if args.command == "ingest":
        index = ingest(settings, args.cut)
        print(f"Indexed {len(index.chunks)} chunks from {len({c.doc for c in index.chunks})} documents. "
              f"Version {index.version}, made with {index.embedder.name}.")
    elif args.command == "ask":
        copilot = create(settings)
        reply = copilot.ask(args.question, role=args.role)
        print(reply.answer)
        for c in reply.citations:
            print(f"  source: {c['title']}, {c['section']}")
        if args.explain:
            print(f"  outcome: {reply.outcome}  notes: {', '.join(reply.notes) or '-'}  brain: {copilot.writer.name}")
            for hit in copilot.find(args.question, args.role):
                print(f"  {hit.score:.4f}  evidence {hit.evidence:.2f}  [{hit.chunk.id}] {hit.chunk.text[:90]}")
    elif args.command == "eval":
        results = evals.run(create(settings, traces=evals.SqliteTraces(":memory:")), evals.golden(args.split))
        if args.failures:
            for r in results:
                if not r.passed:
                    failed = ", ".join(name for name, ok in r.checks.items() if not ok)
                    print(f"{r.row['id']}  [{failed}]  {r.row['question']}\n    wanted: {r.row['clauses'] or 'I do not know'} {r.row['facts']}\n"
                          f"    got:    {r.reply.outcome}: {r.reply.answer}\n    found:  {r.reply.found}")
            print()
        text, good = evals.report(results, evals.thresholds())
        print(text)
        return 0 if good else 1
    elif args.command == "compare":
        print(evals.compare(settings, evals.golden(args.split)))
    elif args.command == "tune":
        print(evals.tune(replace(settings)))
    elif args.command == "review":
        print(review(evals.SqliteTraces(settings.traces_file).rows(args.days)))
    elif args.command == "serve":
        import uvicorn
        uvicorn.run("copilot.api:app", host=args.host, port=args.port)
    return 0


sys.exit(main())
