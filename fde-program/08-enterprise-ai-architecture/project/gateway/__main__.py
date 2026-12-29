"""The AI gateway on the command line.

    python -m gateway serve                          the service on port 8400 (open http://127.0.0.1:8400 to see the fleet)
    python -m gateway status                         features, models, exam results
    python -m gateway eval mini-2                    let a model take the exam
    python -m gateway canary copilot mini-2 10       give a new model to 10% of the people
    python -m gateway promote copilot                the candidate becomes the active model
    python -m gateway rollback copilot               stop the candidate, or go back to the version before
    python -m gateway traffic [--break mini-1]       15 seconds of practice traffic
    python -m gateway report                         what was used today, by whom, and what it cost
    python -m gateway watch                          repeat the exam for all models in use: did one of them get worse?
    python -m gateway cache-lab [--embed ollama]     how dangerous is a "semantic" cache?
"""
from __future__ import annotations

import argparse
import sys

from .core import Gateway
from .registry import NotAllowed, Registry, open_registry
from .store import open_store


def report(rows: list[dict]) -> str:
    if not rows:
        return "Nothing was used yet. Try: python -m gateway traffic"
    head = f"{'day':<12}{'feature':<11}{'model':<10}{'answers':>8}{'cache':>7}{'plan B':>8}{'tokens in':>11}{'out':>8}{'USD':>9}{'USD per 1,000':>15}{'ms':>6}"
    lines = [head, "-" * len(head)]
    for r in rows:
        n = r["answers"]
        lines.append(f"{r['day']:<12}{r['feature']:<11}{r['model']:<10}{n:>8,}{r['from_cache'] / n:>7.0%}{r['saves']:>8}{r['tokens_in']:>11,}{r['tokens_out']:>8,}"
                     f"{r['usd']:>9.4f}{r['usd'] / n * 1000:>15.4f}{r['seconds'] / n * 1000:>6.0f}")
    return "\n".join([*lines, f"{'total':<33}{sum(r['answers'] for r in rows):>8,}{'':>34}{sum(r['usd'] for r in rows):>9.4f}"])


def status(registry: Registry, store) -> str:
    lines = [f"{'feature':<11}{'active':<10}{'candidate':<16}{'plan B':<10}{'budget per day'}", "-" * 62]
    for name, f in registry.features.items():
        candidate = f"{f['candidate']} ({f['share']:g}%)" if f["candidate"] else "-"
        lines.append(f"{name:<11}{f['active']:<10}{candidate:<16}{', '.join(f['fallback']) or '-':<10}{f['budget_usd_per_day']} USD")
    lines += ["", f"{'model':<13}{'exam':>6}{'USD per 1M in/out':>20}   note", "-" * 62]
    for name, m in registry.models.items():
        score = store.score(name)
        lines.append(f"{name:<13}{'-' if score is None else f'{score:.0%}':>6}{m['usd_in']:>12} /{m['usd_out']:>6}   {m.get('note', m['provider'])}")
    return "\n".join(lines)


def take_exam(gateway: Gateway, model: str, save: bool = True) -> tuple[float, list[dict]]:
    from .exam import grade
    m = gateway.registry.models[model]
    ask = lambda q: gateway.providers[m["provider"]].converse(model, m, {"messages": [{"role": "user", "content": [{"text": q}]}], "inferenceConfig": {"maxTokens": 200}})["output"]["message"]["content"][0]["text"]
    score, wrong = grade(ask)
    if save:
        gateway.store.save_score(model, score, [w["id"] for w in wrong])
    return score, wrong


def watch(gateway: Gateway) -> list[dict]:
    """Nobody released anything, and still the answers got worse: a provider can change a model behind the same name. So we repeat the exam every night."""
    out = []
    for model in sorted({f["active"] for f in gateway.registry.features.values()}):
        before, now = gateway.store.score(model), take_exam(gateway, model, save=False)[0]
        out.append({"kind": "quality_check", "model": model, "before": before, "now": now, "worse": before is not None and now < before - 0.03})
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="gateway", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["serve", "status", "eval", "canary", "promote", "rollback", "traffic", "report", "watch", "cache-lab"])
    p.add_argument("--embed", choices=["pretend", "ollama"], default="pretend")
    p.add_argument("words", nargs="*")
    p.add_argument("--break", dest="broken")
    p.add_argument("--seconds", type=float, default=15)
    p.add_argument("--feature")
    p.add_argument("--url", help="for traffic: send it to the running service, for example http://127.0.0.1:8400")
    p.add_argument("--host", default="127.0.0.1", help="for serve: 0.0.0.0 inside a container (Module 10). There, network rules decide who may call")
    a = p.parse_args(argv)
    events = lambda line: print(f"  event: {line['kind']} {line['feature']} {line.get('model', '')} {line.get('why', '')}") if line["kind"] != "model_call" else None
    store = open_store()
    gateway = Gateway(open_registry(), store, log=events)
    try:
        if a.command == "serve":
            import uvicorn

            from .api import create_app
            uvicorn.run(create_app(Gateway(gateway.registry, store)), host=a.host, port=8400, access_log=False)
        elif a.command == "status":
            print(status(gateway.registry, store))
        elif a.command == "eval":
            score, wrong = take_exam(gateway, a.words[0])
            print("\n".join(f"  wrong  {w['id']:<12} {w['answer'][:80]}" for w in wrong))
            kinds = {w["kind"]: sum(x["kind"] == w["kind"] for x in wrong) for w in wrong}
            print(f"{a.words[0]}: {score:.0%} right. Wrong answers by kind: {kinds or 'none'}")
        elif a.command == "canary":
            f = gateway.registry.canary(a.words[0], a.words[1], float(a.words[2]) if len(a.words) > 2 else 5)
            print(f"{f['share']:g}% of the people who use {a.words[0]} now get {f['candidate']}, the others stay on {f['active']}.")
        elif a.command in ("promote", "rollback"):
            f = getattr(gateway.registry, a.command)(a.words[0])
            print(f"{a.words[0]} now uses {f['active']} for everybody.")
        elif a.command == "traffic":
            seen = play_and_count(gateway, a)
            print("  " + ", ".join(f"{n} {what}" for what, n in seen.most_common()))
        elif a.command == "report":
            print(report(store.rows()))
        elif a.command == "watch":
            for r in watch(gateway):
                print(f"{'ALARM' if r['worse'] else 'ok':<7}{r['model']:<10} exam before: {'none' if r['before'] is None else format(r['before'], '.0%')}, tonight: {r['now']:.0%}")
        else:
            from .cachelab import from_ollama, results, table
            print(table(results(from_ollama) if a.embed == "ollama" else results()))
    except NotAllowed as no:
        print(f"Not possible: {no}")
        return 1
    return 0


def play_and_count(gateway: Gateway, a):
    from .traffic import Remote, play
    return play(Remote(a.url) if a.url else gateway, a.seconds, broken=a.broken, only=a.feature)


if __name__ == "__main__":
    sys.exit(main())
