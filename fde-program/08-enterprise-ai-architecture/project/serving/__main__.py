"""Run a language model yourself, or pay per token? Numbers first.

    python -m serving memory     how many conversations fit on one graphics card at the same time?
    python -m serving batching   four ways to serve the same visitors with the same card
    python -m serving cost       your own graphics card against pay per token

The prices and speeds are examples, written at the top of this file. Replace them with today's prices and with your own measurements.
"""
from __future__ import annotations

import heapq
import random
import sys

# Three open models. "KV heads" and "layers" are in the file config.json of every model.
MODELS = {"3 billion": (3.2e9, 28, 8, 128), "8 billion": (8.0e9, 32, 8, 128), "70 billion": (70.6e9, 80, 8, 128)}
CARD_GB, CARD_GB_PER_S, USABLE = 24, 300, 0.90      # one NVIDIA L4, as in the AWS machine g6.xlarge
CARD_USD_PER_HOUR = 0.8048                          # g6.xlarge, on demand, us-east-1, December 2026
SMALL, LARGE = (0.035, 0.14), (0.80, 3.20)          # USD per million tokens in and out: Amazon Nova Micro, and a typical large model
TOKENS_IN, TOKENS_OUT = 900, 120                    # one copilot answer: rules, policy clauses and the question, then the answer
SHARED = 600                                        # this part of the input is the same every time: the rules and the examples


def table(head: list[str], rows: list[list[str]]) -> str:
    wide = [max(len(r[i]) for r in [head, *rows]) + 2 for i in range(len(head))]
    line = lambda r: "".join(c.ljust(w) if i == 0 else c.rjust(w) for i, (c, w) in enumerate(zip(r, wide)))
    return "\n".join([line(head), "-" * sum(wide), *map(line, rows)])


def kv_bytes(layers: int, heads: int, head_size: int, bytes_each: int = 2) -> int:
    """For every token the model keeps two notes (key and value) in every layer. This is its short-term memory."""
    return 2 * layers * heads * head_size * bytes_each


def conversations(model: str, bits: int, tokens: int, card_gb: float = CARD_GB) -> int:
    """What is left on the card after the model itself, divided by the memory of one conversation."""
    parameters, layers, heads, size = MODELS[model]
    left = card_gb * 1e9 * USABLE - parameters * bits / 8
    return max(0, int(left // (kv_bytes(layers, heads, size) * tokens)))


def memory() -> str:
    rows = []
    for name, (parameters, layers, heads, size) in MODELS.items():
        for bits in (16, 8, 4):
            gb = parameters * bits / 8 / 1e9
            fits = [conversations(name, bits, t) for t in (1000, 8000, 32000)]
            rows.append([f"{name}, {bits} bit", f"{gb:.1f}", f"{kv_bytes(layers, heads, size) / 1024:.0f}", *(str(f) if f else "-" for f in fits), f"{CARD_GB_PER_S / gb:.0f}" if any(fits) else "-"])
    return table(["model", "model GB", "KB per token", "with 1,000 tokens", "8,000", "32,000", "tokens/s for one"], rows) + f"""

One card with {CARD_GB} GB; {USABLE:.0%} of it can be used. The middle columns: conversations that fit at the same time.
Last column: for every new token the card reads the whole model once, so {CARD_GB_PER_S} GB/s divided by the model size is the speed limit for one reader."""


def visitors(per_second: float, seconds: float, seed: int = 5) -> list[tuple[float, int]]:
    rng, now, out = random.Random(seed), 0.0, []
    while (now := now + rng.expovariate(per_second)) < seconds:
        out.append((now, max(10, min(400, round(rng.lognormvariate(4.5, 0.7))))))  # most answers are short, some are long
    return out


def serve(people: list[tuple[float, int]], places: int, *, continuous: bool, shared: int = 0) -> dict:
    """One step gives one new token to everybody on the card. A step takes 27 ms plus 0.4 ms per person; reading takes 0.2 ms per input token."""
    waiting, active, now, first, done, tokens, n = list(people), [], 0.0, [], [], 0, 0
    while waiting or active:
        if not active and waiting[0][0] > now:
            now = waiting[0][0]
        free = places - len(active) if continuous else (places if not active else 0)  # the old way: the next group waits until everybody is done
        joining = [p for p in waiting[:free] if p[0] <= now]
        del waiting[:len(joining)]
        if joining:
            now += 0.0002 * (TOKENS_IN - shared) * len(joining)
            for arrived, length in joining:
                n += 1
                heapq.heappush(active, (length, n, arrived, length))
                first.append(now - arrived)
        now += 0.027 + 0.0004 * len(active)
        tokens += len(active)
        active = [(left - 1, i, a, length) for left, i, a, length in active]
        done += [(now - a) for left, _, a, _ in active if left <= 0]
        active = [x for x in active if x[0] > 0]
        heapq.heapify(active)
    pick = lambda values, q: sorted(values)[int(q * (len(values) - 1))]
    return {"minutes": now / 60, "tokens_per_s": tokens / now, "first_p50": pick(first, 0.5), "first_p99": pick(first, 0.99), "all_p50": pick(done, 0.5), "all_p99": pick(done, 0.99)}


def batching() -> str:
    people = visitors(3, 120)
    ways = [("one after the other", 1, False, 0), ("groups of 16, start together", 16, False, 0), ("join at any time, up to 16", 16, True, 0), (f"the same, {SHARED} shared tokens kept", 16, True, SHARED)]
    rows = []
    for name, places, continuous, shared in ways:
        r = serve(people, places, continuous=continuous, shared=shared)
        rows.append([name, f"{r['minutes']:.1f}", f"{r['tokens_per_s']:.0f}", f"{r['first_p50']:.1f}", f"{r['first_p99']:.1f}", f"{r['all_p50']:.1f}", f"{r['all_p99']:.1f}"])
    return f"{len(people)} questions arrive within 2 minutes.\n\n" + table(["way of working", "minutes", "tokens/s", "first word p50 s", "p99 s", "complete p50 s", "p99 s"], rows)


def cost() -> str:
    one = lambda prices: (TOKENS_IN * prices[0] + TOKENS_OUT * prices[1]) / 1e6
    month = CARD_USD_PER_HOUR * 730
    rows = []
    for per_day in (200, 4_000, 40_000, 400_000, 4_000_000):
        busy = per_day * 3 / 24 / 3600 * TOKENS_OUT  # in the busiest hour there is about 3 times the average traffic
        cards = max(2, -(-busy // 350))              # 350 tokens per second per card, see "batching"; at least two, because one can fail
        rows.append([f"{per_day:,}", f"{one(SMALL) * per_day * 30:,.0f}", f"{one(LARGE) * per_day * 30:,.0f}", f"{cards * month:,.0f} ({cards:.0f} cards)"])
    return "USD per month\n\n" + table(["answers per day", "small model, per token", "large model, per token", "small model on own cards"], rows) + f"""

One answer: {TOKENS_IN} tokens in, {TOKENS_OUT} out. One card: USD {month:,.0f} per month, busy or not.
Not in this table: the people who run the cards, look after them at night and update the model."""


if __name__ == "__main__":
    commands = {"memory": memory, "batching": batching, "cost": cost}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    print(commands[sys.argv[1]]())
