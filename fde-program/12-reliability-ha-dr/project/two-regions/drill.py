"""A whole region fails. Do the customers notice?

    python drill.py --local                 two pretend regions inside this program. No account, no cost
    python drill.py                         the two real ones that "terraform apply" has made
    python drill.py --local --own-numbers        the same, but every region makes its own order numbers, as a normal database does
    python drill.py [--local] --last-pieces      both regions sell the same ten pieces at the same moment
    python drill.py break us-east-1         switch one region off (and "repair us-east-1"), for looking around by yourself
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import handler

HERE = Path(__file__).resolve().parent
LET_IT_REST = 5                                      # seconds. After an error we leave a region alone for this long
SKU = "MR-ELE-0001"


# ---- pretend regions ----

class PretendTable:
    """Like a DynamoDB global table: each region has its own copy, news need LAG seconds to the other one, and the last writer wins."""
    LAG = 1.0

    def __init__(self):
        self.items, self.other, self.dark, self.lock = {}, None, False, threading.RLock()

    def put(self, item: dict) -> None:
        with self.lock:
            self.items[item["id"]] = item | {"_when": time.time_ns()}
            threading.Timer(self.LAG, self.other.arrive, [dict(self.items[item["id"]]), self]).start()

    def arrive(self, item: dict, sender: PretendTable) -> None:
        if self.dark or sender.dark:                 # no line between the regions: try again later
            threading.Timer(self.LAG, self.arrive, [item, sender]).start()
            return
        with self.lock:
            if item["_when"] > self.items.get(item["id"], {"_when": 0})["_when"]:
                self.items[item["id"]] = item

    def add(self, item: dict) -> bool:
        with self.lock:
            return item["id"] not in self.items and (self.put(item) or True)

    def take(self, id: str, pieces: int) -> bool:
        with self.lock:
            item = self.items.get(id, {"pieces": 0})
            return item["pieces"] >= pieces and (self.put(item | {"pieces": item["pieces"] - pieces}) or True)

    def get(self, id: str) -> dict | None:
        return {k: v for k, v in self.items[id].items() if k != "_when"} if id in self.items else None

    def ids(self, prefix: str) -> list[str]:
        return [i for i in list(self.items) if i.startswith(prefix)]


class PretendRegion:
    def __init__(self, name: str, table: PretendTable):
        self.name, self.table, self.dies_at = name, table, 0.0

    def send(self, method: str, path: str, body: dict | None = None, key: str = "") -> tuple[int, dict]:
        time.sleep(random.uniform(0.02, 0.06))
        if self.table.dark and time.monotonic() > self.dies_at + 0.5:
            return 503, {}
        answer = handler.handle(self.table, method, path, {"idempotency-key": key}, json.dumps(body or {}), self.name)
        return (599, {}) if self.table.dark else answer      # the worst moment: the order is saved, but the answer gets lost on the way

    def broken(self, yes: bool) -> None:
        self.dies_at, self.table.dark = time.monotonic(), yes


def pretend_regions() -> list[PretendRegion]:
    a, b = PretendTable(), PretendTable()
    a.other, b.other = b, a
    return [PretendRegion("us-east-1", a), PretendRegion("us-west-2", b)]


# ---- real regions ----

class AwsRegion:
    """The function has a web address, but only people of our own AWS account get an answer. So every request is signed with your key."""

    def __init__(self, name: str, url: str, function: str):
        import boto3
        from botocore.config import Config
        from botocore.httpsession import URLLib3Session
        self.name, self.url, self.function = name, url.rstrip("/"), function
        self.key = boto3.Session().get_credentials().get_frozen_credentials()
        self.web = URLLib3Session(timeout=(2, 4), max_pool_connections=20)
        self.aws = boto3.client("lambda", region_name=name, config=Config(retries={"total_max_attempts": 5}))

    def send(self, method: str, path: str, body: dict | None = None, key: str = "") -> tuple[int, dict]:
        from botocore.auth import SigV4Auth
        from botocore.awsrequest import AWSRequest
        from botocore.exceptions import HTTPClientError
        request = AWSRequest(method, self.url + path, data=json.dumps(body) if body else None, headers={"idempotency-key": key} if key else {})
        SigV4Auth(self.key, "lambda", self.name).add_auth(request)
        try:
            answer = self.web.send(request.prepare())
            return answer.status_code, json.loads(answer.content or b"{}")
        except (HTTPClientError, json.JSONDecodeError):
            return 599, {}                           # no answer at all

    def broken(self, yes: bool) -> None:
        settings = self.aws.get_function_configuration(FunctionName=self.function)["Environment"]["Variables"]
        self.aws.update_function_configuration(FunctionName=self.function, Environment={"Variables": settings | {"BROKEN": "yes" if yes else "no"}})
        self.aws.get_waiter("function_updated_v2").wait(FunctionName=self.function)


def real_regions() -> list[AwsRegion]:
    try:
        places = json.loads(subprocess.run(["terraform", f"-chdir={HERE}", "output", "-json", "regions"], capture_output=True, text=True, check=True).stdout)
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError):
        sys.exit("I find no regions. First: terraform init, terraform apply. Or try the pretend ones: python drill.py --local")
    return [AwsRegion(name, place["url"], place["function"]) for name, place in places.items()]


# ---- the app of the customer ----

class App:
    """It knows both addresses and uses the first one. After an error it sends the SAME order with the SAME key to the other one."""

    def __init__(self, regions):
        self.regions, self.rest_until, self.lock = regions, {r.name: 0.0 for r in regions}, threading.Lock()

    def choose(self):
        now = time.monotonic()
        return next((r for r in self.regions if self.rest_until[r.name] <= now), min(self.regions, key=lambda r: self.rest_until[r.name]))

    def order(self, customer: int) -> dict:
        key, start, tries = str(uuid.uuid4()), time.monotonic(), []
        while len(tries) < 6:
            region = self.choose()
            status, answer = region.send("POST", "/orders", {"customer": customer, "sku": SKU, "quantity": 1}, key)
            tries.append((region.name, status))
            if status in (200, 201):
                return {"id": answer["id"], "by": region.name, "tries": tries, "ms": (time.monotonic() - start) * 1000, "at": start}
            with self.lock:
                self.rest_until[region.name] = time.monotonic() + LET_IT_REST
            time.sleep(random.uniform(0, 0.1) * len(tries))
        return {"id": None, "by": None, "tries": tries, "ms": (time.monotonic() - start) * 1000, "at": start}


def how_long_news_need(regions) -> float:
    first, second = regions
    status, order = first.send("POST", "/orders", {"customer": 1, "sku": SKU, "quantity": 1}, str(uuid.uuid4()))
    start = time.monotonic()
    while second.send("GET", f"/orders/{order['id']}")[0] != 200:
        time.sleep(0.02)
    return time.monotonic() - start


def drill(regions, rate: int, seconds: int) -> None:
    first, second = regions
    print(f"An order made in {first.name} can be seen in {second.name} after {statistics.median(how_long_news_need(regions) for _ in range(3)):.1f} seconds.\n")
    before = [set(r.send("GET", "/orders")[1]["ids"]) for r in regions]
    app, results, start = App(regions), [], time.monotonic()
    say = lambda text: print(f"{time.monotonic() - start:5.1f} s   {text}")
    say(f"{rate} orders per second. The app of our customers knows both addresses")
    with ThreadPoolExecutor(24) as pool:
        broken = repaired = False
        for n in range(rate * seconds):
            time.sleep(max(0, start + n / rate - time.monotonic()))
            results.append(pool.submit(app.order, 1000 + n % 500))
            if n == rate * seconds // 3 and not broken:
                broken = pool.submit(first.broken, True)
                say(f"{first.name} is switched off")
            if n == rate * seconds * 2 // 3 and not repaired:
                broken.result()
                repaired = pool.submit(first.broken, False)
                say(f"{first.name} is repaired")
        orders = [r.result() for r in results]
        repaired.result()
    accepted = {o["id"] for o in orders if o["id"]}
    say("the last answer is there")
    moved = [o for o in orders if len(o["tries"]) > 1]
    print(f"\n{len(orders)} orders, {len(accepted)} accepted, {sum(o['id'] is None for o in orders)} customers saw an error."
          f"\n{sum(o['by'] == first.name for o in orders)} were taken by {first.name}, {sum(o['by'] == second.name for o in orders)} by {second.name}. {len(moved)} had to be sent more than once."
          f"\nAn order took {statistics.median(o['ms'] for o in orders):.0f} ms, one that had to move {statistics.median([o['ms'] for o in moved] or [0]):.0f} ms, the slowest {max(o['ms'] for o in orders):.0f} ms.")
    end = time.monotonic() + 30
    while time.monotonic() < end:                    # wait until the two copies have told each other everything
        now = [set(r.send("GET", "/orders")[1].get("ids", [])) - old for r, old in zip(regions, before)]
        if now[0] == now[1]:
            break
        time.sleep(0.5)
    print(f"\n{first.name} knows {len(now[0])} of the new orders, {second.name} {len(now[1])}. "
          + ("The same ones, every order exactly once." if now[0] == now[1] == accepted else f"Not the same! Missing: {len(accepted - now[0])} and {len(accepted - now[1])}, too many: {len((now[0] | now[1]) - accepted)}"))


def last_pieces(regions) -> None:
    """There are ten. What happens if both regions sell at the same moment?"""
    def sell(region, share: str | None) -> int:
        sold = 0
        while region.send("POST", f"/stock/{SKU}/take", {"pieces": 1} | ({"share": share} if share else {}))[0] == 200:
            sold += 1
        return sold

    def both(shares: bool) -> None:
        with ThreadPoolExecutor(2) as pool:
            counts = list(pool.map(lambda r: sell(r, r.name if shares else None), regions))
        print(f"  {regions[0].name} sold {counts[0]}, {regions[1].name} sold {counts[1]}. Together {sum(counts)}, and we had 10." + ("   " + str(sum(counts) - 10) + " customers paid for nothing." if sum(counts) > 10 else ""))

    def fill(shelves: dict) -> None:
        for shelf, pieces in shelves.items():
            regions[0].send("PUT", f"/stock/{shelf}", {"pieces": pieces})
        time.sleep(4)                                # both regions must know it before we open

    print("One shelf for both regions. Each one looks at its own copy:")
    fill({SKU: 10})
    both(False)
    print("\nEach region has its own shelf with five pieces:")
    fill({f"{SKU}:{r.name}": 5 for r in regions})
    both(True)


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", nargs="*", help="nothing, or: break REGION, repair REGION")
    p.add_argument("--local", action="store_true")
    p.add_argument("--last-pieces", action="store_true")
    p.add_argument("--own-numbers", action="store_true", help="only with --local")
    p.add_argument("--rate", type=int, default=10, help="orders per second")
    p.add_argument("--seconds", type=int, default=30)
    a = p.parse_args()
    regions = pretend_regions() if a.local else real_regions()
    if a.local and a.own_numbers:
        handler.order_id = lambda customer, key: "order-" + uuid.uuid4().hex[:16]
    if a.what:
        if len(a.what) != 2 or a.what[0] not in ("break", "repair") or a.what[1] not in [r.name for r in regions]:
            p.error(f"say: break REGION or repair REGION. The regions are {', '.join(r.name for r in regions)}")
        next(r for r in regions if r.name == a.what[1]).broken(a.what[0] == "break")
        print(f"{a.what[1]} is {'switched off' if a.what[0] == 'break' else 'repaired'}")
    elif a.last_pieces:
        last_pieces(regions)
    else:
        drill(regions, a.rate, a.seconds)


if __name__ == "__main__":
    main()
