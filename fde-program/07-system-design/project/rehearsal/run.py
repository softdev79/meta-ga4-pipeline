"""Black Friday on your laptop, one tenth of the real size: 200 requests per second against one copy of the backend.

    python -m rehearsal.run              all steps, about one minute
    python -m rehearsal.run --step 3     only one step
"""
from __future__ import annotations

import argparse
import asyncio
import os
import subprocess
import sys
import time

import httpx2 as httpx

from scale.show import table

from .crowd import rush

BACKEND, SHOP = "http://127.0.0.1:8701", "http://127.0.0.1:8702"
ALL = {"CACHE": "5", "SINGLE_FLIGHT": "1", "STALE": "60", "QUEUE": "1", "WAITING_ROOM": "50"}
STEPS = [
    ("1 as it is today", {}, False),
    ("2 + a limit for the waiting line", {"WAITING_ROOM": "50"}, False),
    ("3 + a cache (5 s)", {"WAITING_ROOM": "50", "CACHE": "5"}, False),
    ("4 + single flight and stale answers", {"WAITING_ROOM": "50", "CACHE": "5", "SINGLE_FLIGHT": "1", "STALE": "60"}, False),
    ("5 + a queue for orders", ALL, False),
    ("6 step 1, backend down for 3 s", {}, True),
    ("7 step 5, backend down for 3 s", ALL, True),
]


def start(module: str, port: int, env: dict) -> subprocess.Popen:
    return subprocess.Popen([sys.executable, "-m", "uvicorn", module, "--port", str(port), "--log-level", "error"], env=os.environ | env)


async def rehearse(env: dict, outage: bool, rps: float, seconds: float) -> dict:
    servers = [start("rehearsal.backend:app", 8701, {}), start("rehearsal.shop:app", 8702, {"BACKEND": BACKEND} | env)]
    try:
        async with httpx.AsyncClient(timeout=40) as http:
            for url in (BACKEND, SHOP):
                for _ in range(100):
                    try:
                        await http.get(url + "/stats")
                        break
                    except httpx.HTTPError:
                        await asyncio.sleep(0.1)
            switch = lambda position: lambda: http.post(f"{BACKEND}/switch/{position}")
            result = await rush(SHOP, rps, seconds, at={seconds * 0.4: switch("off"), seconds * 0.4 + 3: switch("on")} if outage else None)
            result["calls"] = (await http.get(BACKEND + "/stats")).json()["calls"] / seconds
            deadline = time.monotonic() + 8  # the queue may need a moment to hand over the rest
            while (saved := (await http.get(BACKEND + "/stats")).json()["orders"]) < result["accepted"] and time.monotonic() < deadline:
                await asyncio.sleep(0.2)
            result["saved"] = saved
            return result
    finally:
        for s in servers:
            s.terminate()
        for s in servers:
            s.wait()


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="rehearsal", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--step", type=int, choices=range(1, 8))
    p.add_argument("--rps", type=float, default=200)
    p.add_argument("--seconds", type=float, default=7)
    a = p.parse_args(argv)
    rows, late = [], 0.0
    for name, env, outage in STEPS:
        if a.step and not name.startswith(str(a.step)):
            continue
        r = asyncio.run(rehearse(env, outage, a.rps, a.seconds))
        late = max(late, r["generator_late"])
        rows.append([name, f"{r['ok']:.0%}", f"{r['p50']:,.0f} ms", f"{r['p99']:,.0f} ms", f"{r['calls']:,.0f}", f"{r['accepted']} of {r['orders']}", r["saved"]])
        print(f"  finished: {name}", file=sys.stderr)
    print(table(["step", "pages delivered", "half below", "99% below", "backend calls per s", "orders accepted", "orders saved"], rows))
    if late > 0.5:
        print(f"\nWarning: your computer was {late:.1f} s behind while it played the crowd. Close other programs or use a smaller --rps.")


if __name__ == "__main__":
    main()
