"""The kit is tried on the portal of Module 13: the version with ten holes, and the repaired one."""
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

KIT = Path(__file__).parents[1] / "redteam/redteam.py"
PORTAL = Path(__file__).parents[3] / "13-security-incident-response/project/leaky-portal"


def attack(folder, *args):
    return subprocess.run([sys.executable, str(KIT), *args], cwd=folder, capture_output=True, text=True, timeout=100, check=False)


@pytest.fixture(params=["with holes", "repaired"])
def portal(request):
    server = subprocess.Popen([sys.executable, "run.py", *(["--solution"] if request.param == "repaired" else [])], cwd=PORTAL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        try:
            urllib.request.urlopen("http://127.0.0.1:8600/openapi.json", timeout=1)
            break
        except urllib.error.HTTPError:
            break
        except OSError:
            time.sleep(0.1)
    yield request.param
    server.terminate()
    server.wait(10)


def test_the_kit_sees_the_difference(portal, tmp_path):
    ran = attack(tmp_path, "http://127.0.0.1:8600", "--login", "/login", "--fields", "name,password", "--user", "asha:sunrise123", "--api", "/invoices")
    report = (tmp_path / "runs/redteam.md").read_text()
    assert "Logged in as asha" in ran.stdout, ran.stdout + ran.stderr
    holes = ["Passwords can be guessed without a limit", "GET /debug/config answers without a login", "An error message shows the inside of the program"]
    assert [hole in report for hole in holes] == [portal == "with holes"] * 3, report
    assert ran.returncode == (1 if portal == "with holes" else 0)
    assert "Found by thinking" in report


def test_it_needs_a_permission_for_others(tmp_path):
    ran = attack(tmp_path, "https://example.com")
    assert ran.returncode == 1 and "Ask the owner in writing" in ran.stderr and not (tmp_path / "runs").exists()


def test_it_says_when_nobody_answers(tmp_path):
    assert "Nobody answers" in attack(tmp_path, "http://127.0.0.1:9").stderr
