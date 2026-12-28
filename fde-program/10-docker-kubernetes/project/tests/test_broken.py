"""Every fault of the broken-cluster lab: customers or the check notice it, the status is the promised one, and the published answer repairs it."""
import os
import time

import pytest

from conftest import run

FAULTS = {1: ("ImagePullBackOff", "ErrImagePull", "ErrImageNeverPull"), 2: ("CreateContainerConfigError",), 3: ("CrashLoopBackOff", "Error"), 4: ("OOMKilled", "CrashLoopBackOff"),
          5: ("0/1 Running",), 6: (), 7: ("Pending",), 8: ("0/1",)}
CUSTOMERS_SEE = {1: None, 2: "The copilot answers", 3: None, 4: "The copilot answers", 5: "The agent answers", 6: "The website opens", 7: None, 8: "The backend answers"}


def lab(*words: str):
    return run("broken/broken.sh", *map(str, words))


def until(check, seconds: int = 60):
    end = time.monotonic() + seconds
    while not (result := check()) and time.monotonic() < end:
        time.sleep(1.5)
    return result


@pytest.mark.parametrize("fault", FAULTS)
def test_the_fault_can_be_seen_and_the_answer_repairs_it(cluster, fault):
    pods = lambda: " ".join(run("kubectl", "--kubeconfig", cluster, "-n", "meridian", "get", "pods", "--no-headers").stdout.split())
    try:
        assert lab("break", fault).returncode == 0
        if FAULTS[fault]:
            assert until(lambda: any(word in pods() for word in FAULTS[fault])), pods()
        if CUSTOMERS_SEE[fault]:
            assert until(lambda: "FAIL  " + CUSTOMERS_SEE[fault] in lab("check").stdout), lab("check").stdout
        else:  # the old copies still work, so the customers see nothing. Only the check of the copies notices it.
            seen = lab("check").stdout
            assert "PASS  The website opens" in seen and "PASS  The backend answers" in seen and "FAIL" in seen, seen
        assert lab("hint", fault).stdout.strip()
        repair = lab("answer", fault).stdout.strip().splitlines()[-1].strip()
        assert repair.startswith("kubectl ")
        done = run("bash", "-c", repair, env=os.environ | {"KUBECONFIG": cluster})
        assert done.returncode == 0, done.stderr
        assert until(lambda: lab("check").returncode == 0, 90), lab("check").stdout + pods()
    finally:
        lab("repair")
