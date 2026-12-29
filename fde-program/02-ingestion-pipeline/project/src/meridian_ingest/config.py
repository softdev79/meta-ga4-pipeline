"""Settings come from the environment, never from the code. The same build runs on a laptop and in AWS."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_LEGACY = Path(__file__).resolve().parents[4] / "01-fde-launchpad" / "project" / "build" / "meridian_legacy.db"


@dataclass(frozen=True)
class Settings:
    source: str = field(default_factory=lambda: os.getenv("LEGACY_SOURCE", "sqlite"))
    legacy_path: str = field(default_factory=lambda: os.getenv("LEGACY_PATH", str(DEFAULT_LEGACY)))
    legacy_host: str = field(default_factory=lambda: os.getenv("LEGACY_HOST", "127.0.0.1"))
    legacy_user: str = field(default_factory=lambda: os.getenv("LEGACY_USER", "svc_meridian_ingest"))
    # repr=False keeps the password out of logs and error messages, even by accident
    legacy_password: str = field(default_factory=lambda: os.getenv("LEGACY_PASSWORD", ""), repr=False)
    target_url: str = field(default_factory=lambda: os.getenv("TARGET_URL", "sqlite:///landing.db"), repr=False)
    batch_size: int = field(default_factory=lambda: int(os.getenv("BATCH_SIZE", "500")))
    max_bad_rate: float = field(default_factory=lambda: float(os.getenv("MAX_BAD_RATE", "0.05")))

    def open_source(self):
        from .sources import SqliteLegacy, SqlServerLegacy
        if self.source == "sqlite":
            return SqliteLegacy(self.legacy_path)
        if self.source == "sqlserver":
            if not self.legacy_password:
                raise SystemExit("LEGACY_PASSWORD is not set. Export it first; do not put it in a file you commit.")
            return SqlServerLegacy(self.legacy_host, self.legacy_user, self.legacy_password)
        raise SystemExit(f"LEGACY_SOURCE must be 'sqlite' or 'sqlserver', not {self.source!r}")
