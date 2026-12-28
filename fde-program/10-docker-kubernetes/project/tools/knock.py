"""Ask the shop again and again while you release a new version, and count what the customers notice.

    python tools/knock.py http://127.0.0.1:8088 --seconds 40        in one terminal, then release in the other one
"""
import argparse
import json
import os
import threading
import time
from collections import Counter
from http.client import HTTPConnection
from urllib.parse import urlparse


def login(host: str, port: int) -> str:
    c = HTTPConnection(host, port, timeout=10)
    c.request("POST", "/api/auth/login", json.dumps({"username": "priya", "password": os.environ.get("MERIDIAN_DEMO_PASSWORD", "meridian-demo")}), {"Content-Type": "application/json"})
    answer = c.getresponse()
    body = answer.read()
    if answer.status != 200:
        raise SystemExit(f"Login failed: {answer.status} {body[:200]!r}. Set MERIDIAN_DEMO_PASSWORD to the password in .env")
    return json.loads(body)["access_token"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("url")
    parser.add_argument("--seconds", type=float, default=40)
    parser.add_argument("--visitors", type=int, default=8)
    a = parser.parse_args()
    place = urlparse(a.url)
    host, port = place.hostname, place.port or 80
    headers = {"Authorization": f"Bearer {login(host, port)}", "Connection": "close"}   # a new connection every time, like many different customers
    end, results, lock, first_bad, last_bad = time.monotonic() + a.seconds, Counter(), threading.Lock(), [None], [None]
    begin, slowest = time.monotonic(), [0.0]

    def visitor() -> None:
        while (start := time.monotonic()) < end:
            try:
                c = HTTPConnection(host, port, timeout=5)
                c.request("GET", "/api/orders?limit=5", headers=headers)
                answer = c.getresponse()
                answer.read()
                result = str(answer.status)
            except OSError as err:
                result = type(err).__name__
            finally:
                c.close()
            took = time.monotonic() - start
            with lock:
                results[result] += 1
                slowest[0] = max(slowest[0], took)
                if result != "200":
                    first_bad[0] = first_bad[0] or start - begin
                    last_bad[0] = time.monotonic() - begin
            time.sleep(max(0, 0.05 - took))

    threads = [threading.Thread(target=visitor) for _ in range(a.visitors)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    total, good = sum(results.values()), results["200"]
    print(f"{total} visits in {a.seconds:.0f} s: {good} fine, {total - good} errors {dict(results - Counter({'200': good})) or ''}  slowest {slowest[0] * 1000:.0f} ms")
    if first_bad[0] is not None:
        print(f"first error after {first_bad[0]:.1f} s, last one after {last_bad[0]:.1f} s")


main()
