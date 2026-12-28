from __future__ import annotations

import time
from dataclasses import replace

import jwt
import pytest

from copilot.config import Settings
from copilot.evals import fresh


@pytest.fixture(scope="session")
def settings(tmp_path_factory) -> Settings:
    folder = tmp_path_factory.mktemp("copilot")
    return replace(Settings(), brain="offline", vector_index="", index_file=folder / "index.json", traces_file=folder / "traces.db")


@pytest.fixture
def copilot(settings):
    return fresh(settings)


@pytest.fixture
def token(settings):
    def make(role="support", name="sofia", minutes=5, secret=None):
        claims = {"sub": name, "role": role, "iss": "meridian", "exp": time.time() + minutes * 60}
        return jwt.encode(claims, secret or settings.jwt_secret, algorithm="HS256")
    return make
