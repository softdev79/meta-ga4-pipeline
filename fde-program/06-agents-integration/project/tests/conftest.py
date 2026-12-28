import pytest

from agent import sandbox
from agent.auth import Person
from agent.config import Settings


@pytest.fixture
def settings():
    return Settings(brain="offline")


@pytest.fixture
def agent(settings):
    return sandbox.create(settings)


@pytest.fixture
def sofia():
    return Person("sofia", "support")


@pytest.fixture
def priya():
    return Person("priya", "manager")
