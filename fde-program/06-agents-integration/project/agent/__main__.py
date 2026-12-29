"""The agent on the command line.

    python -m agent stories                     the example orders of the sandbox
    python -m agent loop "Where is order 121?"  one question, with the hand-written loop
    python -m agent chat                        talk to it (LangGraph version). --as sofia | priya | arjun
    python -m agent approvals                   refunds that wait for a person
    python -m agent decide ID approve|reject    decide one of them. --as priya for large amounts
    python -m agent audit ORDER                 the whole story of an order
    python -m agent resume                      finish refunds that were approved but not paid
    python -m agent eval                        run all test conversations
    python -m agent mcp [--http]                offer the tools to other programs
    python -m agent mcp-client                  see what another program sees
    python -m agent serve                       the web service on port 8200

Add --sandbox to work with the small Meridian in memory instead of the running services.
"""
from __future__ import annotations

import argparse
import sys

from .auth import Person
from .config import Settings


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="agent", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["stories", "loop", "chat", "approvals", "decide", "audit", "resume", "eval", "mcp", "mcp-client", "serve"])
    p.add_argument("words", nargs="*")
    p.add_argument("--as", dest="user", default="sofia", choices=["sofia", "priya", "arjun"])
    p.add_argument("--sandbox", action="store_true")
    p.add_argument("--http", action="store_true")
    p.add_argument("--host", default="127.0.0.1", help="for serve: 0.0.0.0 inside a container (Module 10)")
    a = p.parse_args(argv)
    settings = Settings()

    if a.command == "stories":
        from .sandbox import stories
        print("Orders in the sandbox:\n" + stories())
        return 0
    if a.command == "eval":
        from .brains import brain_for
        from .evals import run
        text, good = run(settings, brain_for(settings))
        print(text)
        return 0 if good else 1
    if a.command == "mcp-client":
        import anyio

        from .mcp_demo import look
        anyio.run(look, a.http, a.sandbox)
        return 0

    from .refunds import NotAllowed
    from .service import Agent
    if a.sandbox:
        from . import sandbox
        agent = sandbox.create(settings)
        person = Person(a.user, {"sofia": "support", "priya": "manager", "arjun": "ops"}[a.user])
    else:
        agent, person = Agent.create(settings), None

    def me() -> Person:
        return person or log_in(settings, a.user)

    if a.command == "loop":
        from .loop import run as loop
        print(loop(" ".join(a.words) or "Where is order 121?", agent.brain, agent.desk(me())))
    elif a.command == "chat":
        talk(agent, me())
    elif a.command == "approvals":
        for r in agent.refunds.waiting():
            print(f"{r['id']}  order {r['order_id']}  {r['amount_paise'] / 100:,.2f} rupees  needs {r['approver']}\n    {r['reason']} ({r['policy']})")
            print("\n".join(f"    - {e}" for e in r["evidence"]))
    elif a.command == "decide":
        try:
            done = agent.refunds.decide(me(), a.words[0], a.words[1])
            print(f"{done['status']}. {done.get('result', '')}")
        except NotAllowed as no:
            print(f"Not possible: {no.detail}")
            return 1
    elif a.command == "audit":
        for line in agent.store.story(int(a.words[0])):
            print(f"{line['at'][:19]}  {line['who']:<8} {line['kind']:<9} {line.get('what', ''):<16} {line.get('summary', '')}")
    elif a.command == "resume":
        print(f"Looked at {agent.refunds.go_on_with_all()} approved request(s).")
    elif a.command == "mcp":
        from .mcp_server import build, over_the_network
        if a.http:
            over_the_network(agent, "http://127.0.0.1:8210/mcp").run("streamable-http", port=8210, stateless_http=True, json_response=True)
        else:
            someone = me()
            build(agent, lambda: someone).run("stdio")
    elif a.command == "serve":
        import uvicorn

        from .api import create_app
        uvicorn.run(create_app(agent), host=a.host, port=8200)
    return 0


def log_in(settings: Settings, user: str) -> Person:
    from .auth import read_token
    from .calling import Caller
    answer = Caller("The Meridian backend", settings.backend_url).post("/api/auth/login", {"username": user, "password": settings.password})
    return read_token(answer["access_token"], settings.jwt_secret)


def talk(agent, person: Person) -> None:
    print(f"You are {person.name} ({person.role}). Empty line to stop.")
    thread = None
    while question := input("\nyou    > ").strip():
        answer = agent.chat(person, question, thread)
        thread = answer["thread_id"]
        for s in answer["steps"]:
            print(f"         {s['tool']}: {s['summary']}")
        print(f"agent  > {answer['reply']}")


if __name__ == "__main__":
    sys.exit(main())
