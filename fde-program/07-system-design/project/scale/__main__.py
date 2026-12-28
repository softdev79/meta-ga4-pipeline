"""python -m scale NAME       NAME = estimate | balancer | cache | ring | limiter | retries | backlog | shards"""
import importlib
import sys

LABS = ["estimate", "balancer", "cache", "ring", "limiter", "retries", "backlog", "shards"]
if len(sys.argv) < 2 or sys.argv[1] not in LABS:
    print(__doc__)
    sys.exit(2)
importlib.import_module(f"scale.{sys.argv[1]}").main(sys.argv[2:])
