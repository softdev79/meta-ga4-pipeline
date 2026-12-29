"""Every fault of the network lab: the test finds it, and the published answer repairs it. Needs root, so usually: sudo pytest"""
import os
import re
import subprocess

import pytest

from conftest import ROOT, needs

LAB = ROOT / "netlab/netlab.sh"
pytestmark = [needs("ip", "nft", "ss", "curl"), pytest.mark.skipif(os.geteuid() != 0, reason="building networks needs root")]


def lab(*words):
    return subprocess.run([str(LAB), *map(str, words)], capture_output=True, text=True, timeout=60)


@pytest.fixture(scope="module", autouse=True)
def network():
    lab("down")
    assert lab("up").returncode == 0
    yield
    lab("down")


def test_who_reaches_whom():
    result = lab("test")
    assert result.returncode == 0 and "0 problems" in result.stdout, result.stdout


@pytest.mark.parametrize("fault", range(1, 9))
def test_fault(fault):
    assert "Ticket" in lab("break", fault).stdout
    assert lab("hint", fault).stdout.strip()
    broken = lab("test")
    assert broken.returncode > 0 and "BAD" in broken.stdout
    answer = lab("answer", fault).stdout
    fix = answer.strip().splitlines()[-1].strip()
    where = re.search(r"netlab\.sh shell (\w+)", answer)
    command = ["ip", "netns", "exec", f"ml-{where[1]}", "bash", "-c", fix] if where else ["bash", "-c", fix]
    subprocess.run(command, check=True, capture_output=True, timeout=30)
    assert "0 problems" in lab("test").stdout, answer
