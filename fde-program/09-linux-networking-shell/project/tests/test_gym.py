"""Every task of the gym: the check says no at first, and yes after the published solution."""
import os
import re
import subprocess

import pytest

from conftest import ROOT, needs

GYM = ROOT / "linux-gym/gym.sh"
pytestmark = needs("jq", "ss", "awk", "pgrep")


@pytest.fixture(scope="module")
def gym(tmp_path_factory):
    folder = tmp_path_factory.mktemp("gym") / "world"
    env = os.environ | {"GYM": str(folder)}

    def call(*words):
        return subprocess.run([str(GYM), *map(str, words)], capture_output=True, text=True, env=env, timeout=30)

    assert call("start").returncode == 0
    yield call, folder, env
    call("reset")
    assert not folder.exists()


@pytest.mark.parametrize("task", range(1, 25))
def test_task(gym, task):
    call, folder, env = gym
    assert re.search(rf"Task {task} of 24", call("show", task).stdout)
    assert call("hint", task).stdout.strip()
    subprocess.run(["sleep", "0.3"])  # some tasks start a program
    assert call("check", task).returncode == 1, "solved before we did anything"
    subprocess.run(["bash", "-c", call("solution", task).stdout], cwd=folder, env=env, capture_output=True, timeout=20)
    result = call("check", task)
    assert result.returncode == 0, result.stdout


def test_progress_after_all_tasks(gym):
    call, *_ = gym
    assert call("progress").stdout.count("[x]") == 24
    assert "Congratulations" in call("show").stdout
