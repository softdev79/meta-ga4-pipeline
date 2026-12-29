import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE), *[str(HERE / f) for f in ("two-regions", "gameday", "restore-drill", "replica-lab")]]
