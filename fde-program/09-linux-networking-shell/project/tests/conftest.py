import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def run():
    """run("ops-kit/backup.sh", "list", ...) starts a script of this project and returns its code and output."""

    def start(script: str, *words: object, env: dict | None = None, cwd: Path | None = None, stdin: str = "") -> subprocess.CompletedProcess:
        return subprocess.run([str(ROOT / script), *map(str, words)], capture_output=True, text=True, input=stdin, cwd=cwd, env=os.environ | (env or {}), timeout=60)

    return start


def needs(*programs: str):
    missing = [p for p in programs if not shutil.which(p)]
    return pytest.mark.skipif(bool(missing), reason=f"please install: {', '.join(missing)}")
