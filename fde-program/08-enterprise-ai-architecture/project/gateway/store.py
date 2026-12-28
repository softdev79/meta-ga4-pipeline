"""What was used, by whom, and what it cost. In a small file here, in DynamoDB on AWS. The model's exam results are kept here as well."""
from __future__ import annotations

import json
import os
import sqlite3
import threading
from datetime import UTC, datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent


def today() -> str:
    return datetime.now(UTC).date().isoformat()


class FileStore:
    def __init__(self, path: Path | str | None = None) -> None:
        path = path or os.environ.get("GATEWAY_DATA") or PROJECT / "build" / "gateway.db"
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db, self.lock = sqlite3.connect(path, timeout=20, check_same_thread=False, isolation_level=None), threading.Lock()
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS usage (day TEXT, feature TEXT, model TEXT, answers INTEGER, from_cache INTEGER, saves INTEGER,
                tokens_in INTEGER, tokens_out INTEGER, usd REAL, seconds REAL, PRIMARY KEY (day, feature, model));
            CREATE TABLE IF NOT EXISTS exams (model TEXT PRIMARY KEY, score REAL, at TEXT, wrong TEXT);""")

    def ask(self, sql: str, *values) -> list[tuple]:
        with self.lock:
            return self.db.execute(sql, values).fetchall()

    def add(self, feature: str, model: str, *, cached=False, rescued=False, tokens_in=0, tokens_out=0, usd=0.0, seconds=0.0) -> None:
        """One statement that adds to the numbers. Reading, adding and writing back would lose counts when two answers arrive together."""
        self.ask("""INSERT INTO usage VALUES (?, ?, ?, 1, ?, ?, ?, ?, ?, ?) ON CONFLICT DO UPDATE SET answers = answers + 1, from_cache = from_cache + excluded.from_cache,
                    saves = saves + excluded.saves, tokens_in = tokens_in + excluded.tokens_in, tokens_out = tokens_out + excluded.tokens_out,
                    usd = usd + excluded.usd, seconds = seconds + excluded.seconds""", today(), feature, model, int(cached), int(rescued), tokens_in, tokens_out, usd, seconds)

    def spent(self, feature: str) -> float:
        return self.ask("SELECT COALESCE(SUM(usd), 0) FROM usage WHERE day = ? AND feature = ?", today(), feature)[0][0]

    def rows(self) -> list[dict]:
        names = ("day", "feature", "model", "answers", "from_cache", "saves", "tokens_in", "tokens_out", "usd", "seconds")
        return [dict(zip(names, row)) for row in self.ask("SELECT * FROM usage ORDER BY day, feature, model")]

    def score(self, model: str) -> float | None:
        rows = self.ask("SELECT score FROM exams WHERE model = ?", model)
        return rows[0][0] if rows else None

    def save_score(self, model: str, score: float, wrong: list[str]) -> None:
        self.ask("INSERT OR REPLACE INTO exams VALUES (?, ?, ?, ?)", model, score, datetime.now(UTC).isoformat(timespec="seconds"), json.dumps(wrong))


class DynamoStore:
    """pk = USAGE#2026-12-20#copilot, sk = model        and        pk = EXAM, sk = model"""

    def __init__(self, table: str) -> None:
        import boto3
        self.table = boto3.resource("dynamodb").Table(table)

    def add(self, feature: str, model: str, *, cached=False, rescued=False, tokens_in=0, tokens_out=0, usd=0.0, seconds=0.0) -> None:
        values = {"answers": 1, "from_cache": int(cached), "saves": int(rescued), "tokens_in": tokens_in, "tokens_out": tokens_out,
                  "micro_usd": round(usd * 1_000_000), "ms": round(seconds * 1000)}  # whole numbers, so nothing is lost by rounding
        self.table.update_item(Key={"pk": f"USAGE#{today()}#{feature}", "sk": model}, UpdateExpression="ADD " + ", ".join(f"{k} :{k}" for k in values),
                               ExpressionAttributeValues={f":{k}": v for k, v in values.items()})

    def _query(self, pk: str) -> list[dict]:
        from boto3.dynamodb.conditions import Key
        return self.table.query(KeyConditionExpression=Key("pk").eq(pk))["Items"]

    def spent(self, feature: str) -> float:
        return sum(int(i["micro_usd"]) for i in self._query(f"USAGE#{today()}#{feature}")) / 1_000_000

    def rows(self) -> list[dict]:
        out = []
        for i in self.table.scan()["Items"]:
            if i["pk"].startswith("USAGE#"):
                _, day, feature = i["pk"].split("#")
                numbers = {k: int(i[k]) for k in ("answers", "from_cache", "saves", "tokens_in", "tokens_out")}
                out.append({"day": day, "feature": feature, "model": i["sk"], **numbers, "usd": int(i["micro_usd"]) / 1e6, "seconds": int(i["ms"]) / 1000})
        return sorted(out, key=lambda r: (r["day"], r["feature"], r["model"]))

    def score(self, model: str) -> float | None:
        item = self.table.get_item(Key={"pk": "EXAM", "sk": model}).get("Item")
        return int(item["points"]) / 1000 if item else None

    def save_score(self, model: str, score: float, wrong: list[str]) -> None:
        self.table.put_item(Item={"pk": "EXAM", "sk": model, "points": round(score * 1000), "wrong": json.dumps(wrong)})


def open_store():
    table = os.environ.get("GATEWAY_TABLE")
    return DynamoStore(table) if table else FileStore()
