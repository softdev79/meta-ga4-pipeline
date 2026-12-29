"""What happens to every single call: limits, cache, choice of the model, the call itself, plan B, and the bookkeeping."""
from __future__ import annotations

import hashlib
import json
import threading
import time
import uuid
from collections import OrderedDict, defaultdict, deque

from prometheus_client import CollectorRegistry, Counter, Histogram

from .providers import Bedrock, ModelDown, Ollama, Pretend, text_of
from .registry import Registry

SHAPE = ("system", "messages", "inferenceConfig", "toolConfig")


class Refused(Exception):
    def __init__(self, status: int, kind: str, message: str) -> None:
        super().__init__(message)
        self.status, self.kind, self.message = status, kind, message


class Breaker:
    """After 5 failures in a row we leave a model alone for 30 seconds. It gets time to recover, and our users get the plan B at once."""

    def __init__(self, limit: int = 5, pause: float = 30, clock=time.monotonic) -> None:
        self.limit, self.pause, self.clock, self.failures, self.until = limit, pause, clock, defaultdict(int), defaultdict(float)

    def closed(self, model: str) -> bool:
        return self.clock() >= self.until[model]

    def report(self, model: str, good: bool) -> None:
        self.failures[model] = 0 if good else self.failures[model] + 1
        if self.failures[model] >= self.limit:
            self.until[model] = self.clock() + self.pause


class Gateway:
    def __init__(self, registry: Registry, store, providers: dict | None = None, log=lambda line: print(json.dumps(line, ensure_ascii=False), flush=True), clock=time.monotonic) -> None:
        self.registry, self.store, self.log, self.clock = registry, store, log, clock
        registry.scores = store.score
        self.providers = providers or {"pretend": Pretend(), "bedrock": Bedrock(), "ollama": Ollama()}
        self.breaker, self.lock = Breaker(clock=clock), threading.Lock()
        self.cache: OrderedDict[str, tuple[float, dict, str]] = OrderedDict()
        self.coins: dict[str, tuple[float, float]] = {}
        self.canary: dict[str, deque] = defaultdict(lambda: deque(maxlen=50))
        self.numbers = CollectorRegistry()
        self.calls = Counter("gateway_calls", "Calls", ["feature", "model", "result"], registry=self.numbers)
        self.tokens = Counter("gateway_tokens", "Tokens", ["feature", "model", "type"], registry=self.numbers)
        self.usd = Counter("gateway_usd", "Cost in USD", ["feature", "model"], registry=self.numbers)
        self.seconds = Histogram("gateway_seconds", "Time until the answer is complete", ["feature", "model"], registry=self.numbers, buckets=(0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 30))

    # ---- before the call ----------------------------------------------------------------------------------------------

    def _limit_speed(self, feature: str, per_minute: int) -> None:
        with self.lock:  # a token bucket, as in Module 7
            now = self.clock()
            coins, seen = self.coins.get(feature, (per_minute / 6, now))
            coins = min(per_minute / 6, coins + (now - seen) * per_minute / 60)
            self.coins[feature] = (coins - 1 if coins >= 1 else coins, now)
        if coins < 1:
            raise Refused(429, "ThrottlingException", f"{feature} may send {per_minute} requests per minute.")

    def _key(self, model: str, body: dict) -> str:
        """The model name is a part of the key. After a rollout nobody gets an old answer from the model before."""
        return hashlib.sha256(json.dumps([model, {k: body.get(k) for k in SHAPE}], sort_keys=True).encode()).hexdigest()

    # ---- the call -----------------------------------------------------------------------------------------------------

    def converse(self, feature: str, body: dict) -> tuple[dict, dict]:
        """Returns (the answer in Bedrock's shape, facts about how we got it)."""
        rules = self.registry.features.get(feature)
        if rules is None:
            raise Refused(404, "ResourceNotFoundException", f"No feature is called {feature!r}. Known: {', '.join(self.registry.features)}")
        self._limit_speed(feature, rules["requests_per_minute"])
        body = {k: body[k] for k in (*SHAPE, "requestMetadata") if body.get(k)}
        limits = body.setdefault("inferenceConfig", {})
        limits["maxTokens"] = min(limits.get("maxTokens", 10**9), rules["max_output_tokens"])

        about = body.get("requestMetadata", {})
        who, prompt = about.get("conversation") or text_of(body["messages"][:1]), about.get("prompt")
        model, is_candidate = self.registry.choose(feature, who)
        if self.store.spent(feature) >= rules["budget_usd_per_day"]:
            if rules["over_budget"] == "stop":
                self.calls.labels(feature, model, "over_budget").inc()
                raise Refused(429, "ServiceQuotaExceededException", f"{feature} has used its {rules['budget_usd_per_day']} USD for today. Ask {rules['owner']}.")
            model, is_candidate = rules["over_budget"], False

        key, start = self._key(model, body), self.clock()
        if rules["cache_seconds"] and "toolConfig" not in body and (kept := self.cache.get(key)) and kept[0] > start:
            return self._finish(feature, kept[2], kept[1], start, prompt, cached=True)

        tried = []
        for name in [model, *(m for m in rules["fallback"] if m != model)]:
            if not self.breaker.closed(name):
                tried.append(f"{name}: resting")
                continue
            try:
                answer = self.providers[self.registry.models[name]["provider"]].converse(name, self.registry.models[name], body)
            except ModelDown as err:
                self.breaker.report(name, False)
                self._watch_canary(feature, name, is_candidate and name == model, False)
                self.calls.labels(feature, name, "failed").inc()
                tried.append(str(err)[:200])
                continue
            self.breaker.report(name, True)
            self._watch_canary(feature, name, is_candidate and name == model, True)
            if rules["cache_seconds"] and "toolConfig" not in body and name == model:  # never keep an answer of plan B
                with self.lock:
                    self.cache[key] = (start + rules["cache_seconds"], answer, name)
                    while len(self.cache) > 10_000:
                        self.cache.popitem(last=False)
            return self._finish(feature, name, answer, start, prompt, tried=tried, candidate=is_candidate and name == model)
        self.log({"kind": "all_models_failed", "feature": feature, "tried": tried})
        raise Refused(503, "ServiceUnavailableException", "No model answers at the moment. Please try again later.")

    # ---- after the call -----------------------------------------------------------------------------------------------

    def _watch_canary(self, feature: str, model: str, is_candidate: bool, good: bool) -> None:
        """At 3 am nobody looks at a dashboard. So the gateway itself stops a new version that fails too often."""
        if not is_candidate:
            return
        seen = self.canary[f"{feature}:{model}"]
        seen.append(good)
        failed = seen.count(False)
        if len(seen) >= 20 and failed / len(seen) > 0.1 and self.registry.features[feature]["candidate"] == model:
            self.registry.rollback(feature)
            seen.clear()
            self.log({"kind": "automatic_rollback", "feature": feature, "model": model, "why": f"{failed} of the last calls failed"})

    def _finish(self, feature: str, model: str, answer: dict, start: float, prompt: str | None, *, cached=False, tried=(), candidate=False) -> tuple[dict, dict]:
        seconds, used, price = self.clock() - start, answer["usage"], self.registry.models[model]
        t_in, t_out = (0, 0) if cached else (used["inputTokens"], used["outputTokens"])
        usd = (t_in * price["usd_in"] + t_out * price["usd_out"]) / 1_000_000
        self.store.add(feature, model, cached=cached, rescued=bool(tried), tokens_in=t_in, tokens_out=t_out, usd=usd, seconds=seconds)
        self.calls.labels(feature, model, "cached" if cached else "rescued" if tried else "answered").inc()
        self.tokens.labels(feature, model, "input").inc(t_in)
        self.tokens.labels(feature, model, "output").inc(t_out)
        self.usd.labels(feature, model).inc(usd)
        self.seconds.labels(feature, model).observe(seconds)
        facts = {"trace_id": uuid.uuid4().hex[:16], "model": model, "cached": cached, "candidate": candidate, "usd": usd, "tried": list(tried)}
        # The names with gen_ai are the ones of OpenTelemetry, so other tools understand our log. No question and no answer in it: they can hold personal data.
        self.log({"kind": "model_call", "feature": feature, "prompt": prompt, "gen_ai.response.model": model, "gen_ai.usage.input_tokens": t_in, "gen_ai.usage.output_tokens": t_out,
                  "ms": round(seconds * 1000), **{k: facts[k] for k in ("trace_id", "cached", "candidate", "usd", "tried")}})
        return {**answer, "metrics": {"latencyMs": round(seconds * 1000)}}, facts
