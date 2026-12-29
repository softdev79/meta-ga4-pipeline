"""Break something on purpose, on a quiet morning, with everybody in the room. Better than at 3 am.
The cluster of Module 10 must run (cluster.sh up, load, deploy).

    python gameday.py list             the experiments, and what we believe will happen
    python gameday.py 2                do number 2, measure what the customers notice, put everything back
    python gameday.py 1 --again        the same, but the app of the customers tries a second time (with the same number of the order)
    python gameday.py all              one after the other (about 5 minutes)
    python gameday.py report           all results so far as a table for the report

Rules: first everything must be healthy. One change at a time. We know how to put it back. And we stop after two minutes, whatever happens.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from http.client import HTTPConnection
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
CLUSTER = HERE.parents[2] / "10-docker-kubernetes" / "project"
RESULTS = HERE / "runs" / "results.jsonl"
STOP_AFTER = 120                                    # seconds. No experiment may hurt longer than that
WHOLE_SERVER = "meridian-k3s"


def k(*what: str, check: bool = True) -> str:
    env = os.environ | {"KUBECONFIG": os.environ.get("MERIDIAN_KUBECONFIG", str(CLUSTER / ".kubeconfig"))}      # never the cluster of your company
    done = subprocess.run(["kubectl", "-n", "meridian", *what], capture_output=True, text=True, env=env)
    if check and done.returncode:
        sys.exit(f"kubectl {' '.join(what)}\n{done.stderr}")
    return done.stdout


def one_pod(app: str) -> str:
    return random.choice(k("get", "pods", "-l", f"app={app}", "--field-selector=status.phase=Running", "-o", "name").split())


# ---- the customers ----

class Customers:
    """Five doors of the shop, each one asked five times per second. That is our "steady state": the thing that must not change."""
    DOORS = ("website", "look at orders", "place an order", "copilot", "agent")

    def __init__(self, url: str, again: bool = False):
        self.again = again
        place = urlparse(url)
        self.host, self.port, self.seen, self.last, self.end = place.hostname, place.port or 80, {d: [] for d in self.DOORS}, {}, threading.Event()
        status, answer = self.ask("POST", "/api/auth/login", {"username": "priya", "password": self.password()})
        if status != 200:
            sys.exit(f"The shop does not answer at {url} ({status}). First: ./cluster.sh up, load, deploy in 10-docker-kubernetes/project")
        self.token = json.loads(answer)["access_token"]
        shelf = json.loads(self.ask("GET", "/api/stock?limit=200")[1])
        self.goods = []
        for sku in random.sample(sorted({s["sku"] for s in shelf if s["available"] > 50}), 20):      # some things on the shelf are not for sale any more. A "no" to that is a right answer
            self.goods += [sku] * (self.order(sku, str(uuid.uuid4())) == 201)
        self.threads = [threading.Thread(target=self.knock, args=(door,), daemon=True) for door in self.DOORS]

    @staticmethod
    def password() -> str:
        lines = (CLUSTER / ".env").read_text().splitlines() if (CLUSTER / ".env").exists() else []
        return os.environ.get("MERIDIAN_DEMO_PASSWORD") or next((x.split("=", 1)[1] for x in lines if x.startswith("DEMO_PASSWORD=")), "meridian-demo")

    def ask(self, method: str, path: str, body: dict | None = None, key: str = "") -> tuple[int, bytes]:
        c = HTTPConnection(self.host, self.port, timeout=3)
        try:
            head = {"Content-Type": "application/json", "Connection": "close", "Idempotency-Key": key} | ({"Authorization": f"Bearer {self.token}"} if hasattr(self, "token") else {})
            c.request(method, path, json.dumps(body) if body else None, head)
            answer = c.getresponse()
            return answer.status, answer.read()
        except OSError:
            return 0, b""
        finally:
            c.close()

    def order(self, sku: str, key: str) -> int:
        return self.ask("POST", "/api/orders", {"customer_id": 1 + sum(key.encode()) % 50, "payment_method": "upi", "lines": [{"sku": sku, "quantity": 1}]}, key)[0]

    def visit(self, door: str, key: str) -> int:
        if door == "place an order":
            return self.order(self.goods[sum(key.encode()) % len(self.goods)], key)      # the same key is always the same order
        return self.ask("GET", {"website": "/", "look at orders": "/api/orders?limit=5", "copilot": "/copilot/health", "agent": "/agent/health"}[door])[0]

    def knock(self, door: str) -> None:
        while not self.end.is_set():
            start = time.monotonic()
            key = str(uuid.uuid4())
            status = self.visit(door, key)
            if self.again and status not in (200, 201):
                time.sleep(random.uniform(0.1, 0.3))
                status = self.visit(door, key)       # the same key: if the first try did arrive, we get the same order back and not a second one
            self.seen[door].append((start, time.monotonic(), status in (200, 201)))
            self.last[door] = status
            self.end.wait(max(0, start + 0.2 - time.monotonic()))

    def healthy(self, seconds: float) -> bool:
        """Has every door given only good answers in the last SECONDS?"""
        since = time.monotonic() - seconds
        latest = [[ok for start, _, ok in list(self.seen[d]) if start >= since] for d in self.DOORS]
        return all(x and all(x) for x in latest)

    def trouble(self, door: str, since: float) -> tuple[float, int, int, float]:
        """How many seconds without a good answer, failed visits, all visits, slowest good answer in ms."""
        visits = [v for v in self.seen[door] if v[0] >= since]
        dark, last_good = 0.0, since
        for start, _, ok in visits:
            if ok:
                dark = max(dark, start - last_good if any(not o and last_good <= s < start for s, _, o in visits) else 0.0)
                last_good = start
        if visits and not visits[-1][2]:
            dark = max(dark, visits[-1][1] - last_good)
        good = [end - start for start, end, ok in visits if ok]
        return dark, sum(not ok for *_, ok in visits), len(visits), max(good, default=0) * 1000


# ---- the experiments ----

@dataclass
class Experiment:
    title: str
    question: str
    believe: dict[str, float]                       # door: how many seconds of trouble we accept. Doors that are not here: none
    do: callable
    undo: callable = lambda: None
    needs: str = ""
    lesson: str = ""
    hold: float = 0                                 # seconds until we put it back by hand
    doors: dict = field(default_factory=dict)


def cut_the_line(yes: bool) -> None:
    """Rules of Kubernetes only give permissions. A second rule "nobody" next to "the backend may" changes nothing (we tried it!). So we take the permission away."""
    file = HERE / "runs" / "to-db.json"
    if yes:
        file.parent.mkdir(exist_ok=True)
        file.write_text(k("get", "networkpolicy", "to-db", "-o", "jsonpath={.spec.ingress}"))
    k("patch", "networkpolicy", "to-db", "--type=json", "-p", json.dumps([{"op": "replace", "path": "/spec/ingress", "value": [] if yes else json.loads(file.read_text())}]))
    if yes:
        time.sleep(4)                               # open connections keep working, so we also restart the backends
        k("delete", "pod", "-l", "app=api", "--grace-period=1", "--wait=false")


def slow_neighbour(yes: bool) -> None:
    """A program next to ours that eats all processors of the server. It has no request and no limit for the processor."""
    if not yes:
        k("delete", "pod", "gameday-hog", "--ignore-not-found", "--grace-period=0", "--force", check=False)
        return
    image = k("get", "deploy", "api", "-o", "jsonpath={.spec.template.spec.containers[0].image}")
    burn = 'i=0; while [ $i -lt $(($(nproc) * 4)) ]; do (while :; do :; done) & i=$((i+1)); done; wait'
    pod = {"apiVersion": "v1", "kind": "Pod", "metadata": {"name": "gameday-hog", "labels": {"app": "hog"}},
           "spec": {"restartPolicy": "Never", "automountServiceAccountToken": False, "securityContext": {"runAsNonRoot": True, "seccompProfile": {"type": "RuntimeDefault"}},
                    "containers": [{"name": "hog", "image": image, "imagePullPolicy": "IfNotPresent", "command": ["sh", "-c", burn], "resources": {"limits": {"memory": "64Mi"}},
                                    "securityContext": {"allowPrivilegeEscalation": False, "capabilities": {"drop": ["ALL"]}}}]}}
    apply(pod)


def apply(thing: dict) -> None:
    (HERE / "runs").mkdir(exist_ok=True)
    file = HERE / "runs" / "gameday.json"
    file.write_text(json.dumps(thing))
    k("apply", "-f", str(file))


EXPERIMENTS = {
    1: Experiment("One of the two backends dies", "Nobody notices: the other one takes all visitors.", {},
                  lambda: k("delete", one_pod("api"), "--grace-period=0", "--force", "--wait=false"),
                  lesson="Two copies are only worth something if nobody has to act. A visit that was inside the dead copy can still be lost."),
    2: Experiment("The only copilot dies", "The copilot is away for less than 20 seconds. Orders work.", {"copilot": 20},
                  lambda: k("delete", one_pod("copilot"), "--grace-period=0", "--force", "--wait=false"),
                  lesson="One copy means: every crash and every release is a gap. We accept that for the copilot. For orders we would not."),
    3: Experiment("The database dies", "No orders for less than 30 seconds, then everything is back without a person.", {"look at orders": 30, "place an order": 30},
                  lambda: k("delete", "pod", "db-0", "--grace-period=0", "--force", "--wait=false"),
                  lesson="This is our single point of failure. The website still loads, but it is empty. On AWS the second copy (Multi-AZ) makes the gap shorter, not zero."),
    4: Experiment("The shipping partner is away", "The shop does not care. Only the agent cannot track parcels.", {},
                  lambda: k("scale", "deployment/partners", "--replicas=0"), lambda: k("scale", "deployment/partners", "--replicas=1"), hold=20,
                  lesson="We never wait for a partner while a customer is waiting for us."),
    5: Experiment("The line to the database is cut for 20 seconds", "Orders fail as long as the line is cut. A few seconds later everything works again.", {"look at orders": 30, "place an order": 30},
                  lambda: cut_the_line(True), lambda: cut_the_line(False), hold=20,
                  lesson="On our first game day the shop was dark for 45 seconds, although the line was cut for only 20. Our backend gave up when it found no database at the start, and Kubernetes waited longer and longer before it tried again. Now it stays, says \"not ready\" and tries every second."),
    6: Experiment("A greedy neighbour eats all processors", "It gets slower, but there are no errors.", {},
                  lambda: slow_neighbour(True), lambda: slow_neighbour(False), hold=20,
                  lesson="Every container of ours has a \"request\" for the processor. When there is not enough, everybody gets a share as big as the request, so the greedy one without a request gets the leftovers."),
    7: Experiment("The whole server is switched off and on", "Everything is away for less than 90 seconds and comes back in the right order by itself.", dict.fromkeys(Customers.DOORS, 90),
                  lambda: subprocess.run(["docker", "restart", "-t", "2", WHOLE_SERVER], check=True, capture_output=True), needs="the cluster of cluster.sh in Docker",
                  lesson="One server is one point of failure, however many containers we have on it. That is why a serious shop has at least three, in different buildings."),
}


def run(number: int, url: str, again: bool = False) -> dict:
    x = EXPERIMENTS[number]
    print(f"\n{number}. {x.title}\n   We believe: {x.question}")
    customers = Customers(url, again)
    for t in customers.threads:
        t.start()
    time.sleep(6)
    if not customers.healthy(5):
        sick = ", ".join(f"{d} ({s or 'no answer'})" for d, s in customers.last.items() if s not in (200, 201))
        sys.exit(f"   Not everything is healthy, so we do not start: {sick or 'some visits failed'}. Look at: kubectl -n meridian get pods")
    start = time.monotonic()
    print("   broken now ...")
    x.do()
    time.sleep(max(4.0, x.hold))
    x.undo()
    time.sleep(6)
    while not (customers.healthy(6) and all_ready()) and time.monotonic() - start < STOP_AFTER:
        time.sleep(0.5)
    customers.end.set()
    for t in customers.threads:
        t.join()
    held, rows = True, {}
    for door in customers.DOORS:
        dark, failed, visits, slowest = customers.trouble(door, start)
        fine = dark <= x.believe.get(door, 0) if door in x.believe else failed == 0
        held &= fine
        rows[door] = {"dark": round(dark, 1), "failed": failed, "visits": visits, "slowest_ms": round(slowest)}
        print(f"   {door:16} {'no trouble' if not failed else f'{dark:5.1f} s without an answer':28} {failed:3} of {visits:3} visits failed   slowest {slowest:5.0f} ms   {'' if fine else '<- not what we believed'}")
    print(f"   {'As we believed.' if held else 'SURPRISE: write it down, find out why, repair it, do it again.'}\n   {x.lesson}")
    result = {"when": f"{datetime.now():%Y-%m-%d %H:%M}", "number": number, "title": x.title, "believed": x.question, "held": held, "doors": rows}
    RESULTS.parent.mkdir(exist_ok=True)
    with RESULTS.open("a") as f:
        f.write(json.dumps(result) + "\n")
    return result


def all_ready() -> bool:
    lines = k("get", "deploy,statefulset", "--no-headers", check=False).splitlines()
    return bool(lines) and all(len(set(line.split()[1].split("/"))) == 1 and not line.split()[1].startswith("0") for line in lines)


def report() -> str:
    if not RESULTS.exists():
        return "No results yet. Start with: python gameday.py 1"
    last = {r["number"]: r for r in map(json.loads, RESULTS.read_text().splitlines())}
    out = ["| # | What we broke | What we believed | What the customers noticed | As believed? |", "|---|---|---|---|---|"]
    for n, r in sorted(last.items()):
        seen = "; ".join(f"{door}: {d['dark']:.0f} s, {d['failed']} errors" for door, d in r["doors"].items() if d["failed"]) or "nothing"
        out.append(f"| {n} | {r['title']} | {r['believed']} | {seen} | {'yes' if r['held'] else '**no**'} |")
    return "\n".join(out)


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", help="list, all, report, or a number")
    p.add_argument("--url", default=os.environ.get("URL", "http://127.0.0.1:8088"))
    p.add_argument("--again", action="store_true", help="the app tries a second time")
    a = p.parse_args()
    if a.what == "list":
        for n, x in EXPERIMENTS.items():
            print(f"{n}. {x.title}\n   We believe: {x.question}")
    elif a.what == "report":
        print(report())
    elif a.what == "all":
        for n in EXPERIMENTS:
            run(n, a.url, a.again)
        print("\n" + report())
    elif a.what.isdigit() and int(a.what) in EXPERIMENTS:
        run(int(a.what), a.url, a.again)
    else:
        p.error(f"say list, all, report or a number from 1 to {len(EXPERIMENTS)}")


if __name__ == "__main__":
    main()
