"""Requests that wait for a person, and the audit log. In a file on your computer, or in DynamoDB on AWS. Same methods, same behaviour."""
from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path

OPEN = ("waiting", "approved")  # as long as a request is in one of these, the order can have no second one


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


class FileStore:
    def __init__(self, path: Path | str) -> None:
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db, self.lock = sqlite3.connect(path, check_same_thread=False, isolation_level=None), threading.Lock()
        self.db.executescript("""
            PRAGMA journal_mode = WAL;
            CREATE TABLE IF NOT EXISTS approvals (id TEXT PRIMARY KEY, order_id INTEGER, status TEXT, body TEXT);
            CREATE UNIQUE INDEX IF NOT EXISTS one_open_request ON approvals(order_id) WHERE status IN ('waiting', 'approved');
            CREATE TABLE IF NOT EXISTS audit (n INTEGER PRIMARY KEY, at TEXT, order_id INTEGER, thread_id TEXT, body TEXT);""")

    def _all(self, sql: str, *values) -> list:
        with self.lock:
            return self.db.execute(sql, values).fetchall()

    def open(self, request: dict) -> dict:
        """Save a new request, or give back the one that is already open. The database decides, so two at once cannot both win."""
        try:
            self._all("INSERT INTO approvals VALUES (?, ?, ?, ?)", request["id"], request["order_id"], request["status"], json.dumps(request))
            return request
        except sqlite3.IntegrityError:
            return json.loads(self._all("SELECT body FROM approvals WHERE order_id = ? AND status IN ('waiting', 'approved')", request["order_id"])[0][0])

    def get(self, request_id: str) -> dict | None:
        rows = self._all("SELECT body FROM approvals WHERE id = ?", request_id)
        return json.loads(rows[0][0]) if rows else None

    def with_status(self, status: str) -> list[dict]:
        return [json.loads(row[0]) for row in self._all("SELECT body FROM approvals WHERE status = ?", status)]

    def change(self, request_id: str, old: str, new: str, **fields) -> bool:
        """Change the status only if it still is `old`. True means: we did it. False means: somebody was faster."""
        body = self.get(request_id) | {"status": new, **fields}
        with self.lock:
            return self.db.execute("UPDATE approvals SET status = ?, body = ? WHERE id = ? AND status = ?", (new, json.dumps(body), request_id, old)).rowcount == 1

    def log(self, kind: str, who: str = "agent", order_id: int | None = None, thread_id: str = "", **more) -> None:
        self._all("INSERT INTO audit (at, order_id, thread_id, body) VALUES (?, ?, ?, ?)", now(), order_id, thread_id,
                  json.dumps({"kind": kind, "who": who, **more}, default=str))

    def story(self, order_id: int) -> list[dict]:
        return [{"at": at, **json.loads(body)} for at, body in self._all("SELECT at, body FROM audit WHERE order_id = ? ORDER BY n", order_id)]


class DynamoStore:
    """One table, three kinds of rows:
        pk = APPROVAL        sk = request id        the request
        pk = OPEN#105964     sk = OPEN              a marker: this order has an open request
        pk = AUDIT#105964    sk = time # random     one line of the audit log
    """

    def __init__(self, table: str, region: str) -> None:
        import boto3
        self.table = boto3.resource("dynamodb", region_name=region).Table(table)

    def open(self, request: dict) -> dict:
        client, name = self.table.meta.client, self.table.name
        try:
            client.transact_write_items(TransactItems=[  # both rows or none
                {"Put": {"TableName": name, "Item": {"pk": f"OPEN#{request['order_id']}", "sk": "OPEN", "request_id": request["id"]},
                         "ConditionExpression": "attribute_not_exists(pk)"}},
                {"Put": {"TableName": name, "Item": {"pk": "APPROVAL", "sk": request["id"], "state": request["status"], "body": json.dumps(request)}}}])
            return request
        except client.exceptions.TransactionCanceledException:
            marker = self.table.get_item(Key={"pk": f"OPEN#{request['order_id']}", "sk": "OPEN"}, ConsistentRead=True)["Item"]
            return self.get(marker["request_id"])

    def get(self, request_id: str) -> dict | None:
        item = self.table.get_item(Key={"pk": "APPROVAL", "sk": request_id}, ConsistentRead=True).get("Item")
        return json.loads(item["body"]) if item else None

    def with_status(self, status: str) -> list[dict]:
        from boto3.dynamodb.conditions import Attr, Key
        found, start = [], {}
        while True:
            page = self.table.query(KeyConditionExpression=Key("pk").eq("APPROVAL"), FilterExpression=Attr("state").eq(status), **start)
            found += [json.loads(i["body"]) for i in page["Items"]]
            if "LastEvaluatedKey" not in page:
                return found
            start = {"ExclusiveStartKey": page["LastEvaluatedKey"]}

    def change(self, request_id: str, old: str, new: str, **fields) -> bool:
        body, client = self.get(request_id) | {"status": new, **fields}, self.table.meta.client
        steps = [{"Update": {"TableName": self.table.name, "Key": {"pk": "APPROVAL", "sk": request_id}, "UpdateExpression": "SET #s = :new, body = :body",
                             "ConditionExpression": "#s = :old", "ExpressionAttributeNames": {"#s": "state"},
                             "ExpressionAttributeValues": {":new": new, ":old": old, ":body": json.dumps(body)}}}]
        if new not in OPEN:  # the request is finished, so the order may have a new one
            steps.append({"Delete": {"TableName": self.table.name, "Key": {"pk": f"OPEN#{body['order_id']}", "sk": "OPEN"}}})
        try:
            client.transact_write_items(TransactItems=steps)
        except client.exceptions.TransactionCanceledException:
            return False
        return True

    def log(self, kind: str, who: str = "agent", order_id: int | None = None, thread_id: str = "", **more) -> None:
        self.table.put_item(Item={"pk": f"AUDIT#{order_id or thread_id or 'agent'}", "sk": f"{now()}#{uuid.uuid4().hex[:6]}",
                                  "body": json.dumps({"kind": kind, "who": who, "thread_id": thread_id, **more}, default=str)})

    def story(self, order_id: int) -> list[dict]:
        from boto3.dynamodb.conditions import Key
        rows = self.table.query(KeyConditionExpression=Key("pk").eq(f"AUDIT#{order_id}"))["Items"]
        return [{"at": r["sk"].split("#")[0], **json.loads(r["body"])} for r in rows]
