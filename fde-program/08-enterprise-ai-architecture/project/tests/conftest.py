import json
import os
import shutil
import sys

os.environ.update(AWS_ACCESS_KEY_ID="test", AWS_SECRET_ACCESS_KEY="test", AWS_DEFAULT_REGION="us-east-1")
sys.dont_write_bytecode = True

import pytest

from gateway.core import Gateway
from gateway.providers import ModelDown, Pretend
from gateway.registry import PROJECT, Registry
from gateway.store import FileStore


class Clock:
    now = 1000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def lines() -> list[dict]:
    return []


@pytest.fixture
def gateway(tmp_path, clock, lines) -> Gateway:
    """A complete gateway with its own copy of the settings, a clock that we move by hand, and models that answer at once."""
    shutil.copy(PROJECT / "features.json", tmp_path / "features.json")
    Pretend.broken = set()
    return Gateway(Registry(features=tmp_path / "features.json"), FileStore(":memory:"), {"pretend": Pretend(sleep=lambda s: None)}, log=lines.append, clock=clock)


def ask(text: str, person: str | None = None, **more) -> dict:
    return {"messages": [{"role": "user", "content": [{"text": text}]}], **({"requestMetadata": {"conversation": person}} if person else {}), **more}


def change(gateway: Gateway, feature: str, **fields) -> None:
    gateway.registry._change(feature, **fields)


__all__ = ["ModelDown", "ask", "change", "json"]
