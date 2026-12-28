"""Which models exist, which feature uses which one, and how a new version gets into production: evaluate, canary, promote or roll back."""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent


class NotAllowed(Exception):
    """A rule of the rollout says no. The text explains why."""


class Registry:
    """The settings live in features.json, not in the code. So a rollback takes a second and needs no new release."""

    def __init__(self, models: Path | None = None, features: Path | None = None, scores=lambda model: None) -> None:
        self.models_file = models or PROJECT / "models.json"
        self.features_file = features or Path(os.environ.get("GATEWAY_FEATURES_FILE", PROJECT / "features.json"))
        self.models = json.loads(self.models_file.read_text(encoding="utf-8"))
        self.scores, self.lock, self.stamp, self._features = scores, threading.RLock(), None, {}
        for name, f in self.features.items():
            for model in [f["active"], *f["fallback"], *filter(None, [f["candidate"]])]:
                if model not in self.models:
                    raise ValueError(f"feature {name!r} uses the model {model!r}, which is not in {self.models_file.name}")

    @property
    def features(self) -> dict:
        """Read the file again when somebody changed it. No restart needed."""
        with self.lock:
            stamp = self.features_file.stat().st_mtime_ns
            if stamp != self.stamp:
                self._features, self.stamp = json.loads(self.features_file.read_text(encoding="utf-8")), stamp
            return self._features

    def _change(self, feature: str, **fields) -> dict:
        with self.lock:
            everything = self.features
            everything[feature].update(fields)
            self._save(json.dumps(everything, indent=2) + "\n")
            self.stamp = None
            return self.features[feature]

    def _save(self, text: str) -> None:
        new = self.features_file.with_suffix(".new")
        new.write_text(text, encoding="utf-8")
        new.replace(self.features_file)  # in one step, so nobody ever reads half a file

    def choose(self, feature: str, who: str) -> tuple[str, bool]:
        """(model, is it the candidate?). The same person always gets the same version, otherwise the copilot changes its mind all the time."""
        f = self.features[feature]
        if f["candidate"] and f["share"]:
            place = int.from_bytes(hashlib.blake2b(f"{feature}:{f['candidate']}:{who}".encode(), digest_size=4).digest()) % 1000
            if place < f["share"] * 10:
                return f["candidate"], True
        return f["active"], False

    def canary(self, feature: str, model: str, share: float) -> dict:
        """Give a new model to a few percent of the users. Only if it passed the same exam as the current one."""
        f = self.features[feature]
        if model not in self.models:
            raise NotAllowed(f"There is no model {model!r}.")
        if model == f["active"]:
            raise NotAllowed(f"{model} is already in use.")
        new, old = self.scores(model), self.scores(f["active"])
        if new is None or old is None:
            missing = model if new is None else f["active"]
            raise NotAllowed(f"{missing} has no exam result yet. Run: python -m gateway eval {missing}")
        if new < old:
            raise NotAllowed(f"{model} got {new:.0%} in the exam, {f['active']} got {old:.0%}. A cheaper model that is wrong more often is not cheaper.")
        return self._change(feature, candidate=model, share=share)

    def promote(self, feature: str) -> dict:
        f = self.features[feature]
        if not f["candidate"]:
            raise NotAllowed("There is no candidate.")
        return self._change(feature, active=f["candidate"], candidate=None, share=0, previous=f["active"])

    def rollback(self, feature: str) -> dict:
        """A candidate is stopped. Without a candidate we go back to the version before."""
        f = self.features[feature]
        if f["candidate"]:
            return self._change(feature, candidate=None, share=0)
        if not f.get("previous"):
            raise NotAllowed("There is no earlier version.")
        return self._change(feature, active=f["previous"], previous=f["active"])


class ParameterRegistry(Registry):
    """On AWS the same settings live in Parameter Store. It keeps the older versions, so you can see who changed what, and when."""

    def __init__(self, name: str) -> None:
        import boto3
        self.name, self.ssm = name, boto3.client("ssm")
        super().__init__()

    @property
    def features(self) -> dict:
        with self.lock:
            if self.stamp is None or time.monotonic() - self.stamp > 20:  # every copy of the function sees a change after 20 seconds at the latest
                self._features = json.loads(self.ssm.get_parameter(Name=self.name)["Parameter"]["Value"])
                self.stamp = time.monotonic()
            return self._features

    def _save(self, text: str) -> None:
        self.ssm.put_parameter(Name=self.name, Value=text, Type="String", Overwrite=True)


def open_registry() -> Registry:
    """GATEWAY_FEATURES=/meridian/gateway/features works with the settings on AWS, also from your own terminal."""
    name = os.environ.get("GATEWAY_FEATURES")
    return ParameterRegistry(name) if name else Registry()
