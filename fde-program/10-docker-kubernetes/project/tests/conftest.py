import subprocess
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]


def run(*command: str, timeout: int = 200, **more) -> subprocess.CompletedProcess:
    return subprocess.run(command, cwd=PROJECT, capture_output=True, text=True, timeout=timeout, **more)


@pytest.fixture(scope="session")
def cluster():
    """The tests that need a running cluster are skipped when there is none."""
    config = PROJECT / ".kubeconfig"
    if not config.exists() or run("kubectl", "--kubeconfig", str(config), "-n", "meridian", "get", "deployment", "api").returncode:
        pytest.skip("no cluster: ./cluster.sh up, load, deploy")
    return str(config)
