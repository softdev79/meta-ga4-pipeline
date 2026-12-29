"""One JSON object per line. People can read it, and CloudWatch can search and graph it."""
from __future__ import annotations

import json
import logging
import sys
from datetime import datetime, timezone

STANDARD = set(vars(logging.makeLogRecord({}))) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {"ts": datetime.fromtimestamp(record.created, timezone.utc).isoformat(timespec="milliseconds"),
                 "level": record.levelname, "msg": record.getMessage()}
        entry |= {key: value for key, value in vars(record).items() if key not in STANDARD}
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, default=str, ensure_ascii=False)


def setup(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stderr)  # logs to stderr, results to stdout, so "| jq" works on results
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger("meridian_ingest")
    logger.handlers[:] = [handler]
    logger.setLevel(level)
    logger.propagate = False
