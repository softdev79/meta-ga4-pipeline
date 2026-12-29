"""The order desk of Meridian. The same program runs in two regions, and both have a copy of the same DynamoDB table.

    POST /orders              {"customer": 17, "sku": "MR-APP-0073", "quantity": 2}   and the header Idempotency-Key
    GET  /orders/ID           one order
    GET  /orders              the numbers of all orders this region knows (only for the drill)
    POST /stock/SKU/take      {"pieces": 1, "share": "us-east-1"}   sell something from the shelf
    PUT  /stock/SKU           {"pieces": 10}
    GET  /health
"""
import hashlib
import json
import os
import re
import time

import boto3
from botocore.exceptions import ClientError

HERE = os.environ.get("AWS_REGION", "here")


class Table:
    """The few things that we need from DynamoDB. drill.py has a pretend one with the same functions."""

    def __init__(self, name: str):
        self.table = boto3.resource("dynamodb").Table(name)

    def add(self, item: dict) -> bool:
        return self._try(self.table.put_item, Item=item, ConditionExpression="attribute_not_exists(id)")

    def get(self, id: str) -> dict | None:
        return self.table.get_item(Key={"id": id}, ConsistentRead=True).get("Item")

    def put(self, item: dict) -> None:
        self.table.put_item(Item=item)

    def take(self, id: str, pieces: int) -> bool:
        return self._try(self.table.update_item, Key={"id": id}, UpdateExpression="SET pieces = pieces - :n", ConditionExpression="pieces >= :n", ExpressionAttributeValues={":n": pieces})

    def ids(self, prefix: str) -> list[str]:
        found, more = [], {}
        while True:
            page = self.table.scan(ProjectionExpression="id", ConsistentRead=True, **more)
            found += [i["id"] for i in page["Items"] if i["id"].startswith(prefix)]
            if "LastEvaluatedKey" not in page:
                return found
            more = {"ExclusiveStartKey": page["LastEvaluatedKey"]}

    @staticmethod
    def _try(call, **what) -> bool:
        try:
            call(**what)
            return True
        except ClientError as error:
            if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
                return False
            raise


def order_id(customer: int, key: str) -> str:
    """The number comes out of the request itself. If the app sends the same order to the other region, that region makes the same number,
    and when the two copies meet, there is still only one order. A counter ("the next number is 4711") would give two."""
    return "order-" + hashlib.sha256(f"{customer}:{key}".encode()).hexdigest()[:16]


def handle(table, method: str, path: str, headers: dict, body: str, region: str) -> tuple[int, dict]:
    if path == "/health":
        return 200, {"status": "ok", "region": region}
    if method == "GET" and path == "/orders":
        return 200, {"region": region, "ids": table.ids("order-")}
    if method == "GET" and (found := re.fullmatch(r"/orders/(order-[0-9a-f]{16})", path)):
        order = table.get(found[1])
        return (200, order | {"answered_by": region}) if order else (404, {"code": "not_found", "detail": "This region does not know the order (yet)."})
    try:
        sent = json.loads(body or "{}")
        if method == "POST" and path == "/orders":
            key, customer, quantity = headers.get("idempotency-key", ""), int(sent["customer"]), int(sent["quantity"])
            if not re.fullmatch(r"[\w-]{8,100}", key) or not 1 <= quantity <= 100 or not re.fullmatch(r"MR-[A-Z]{3}-\d{4}", sent["sku"]):
                raise ValueError
            order = {"id": order_id(customer, key), "customer": customer, "sku": sent["sku"], "quantity": quantity, "status": "placed", "region": region, "at": int(time.time())}
            new = table.add(order)
            return (201 if new else 200), order if new else table.get(order["id"])      # the second time: the same answer, nothing new
        if method == "PUT" and (found := re.fullmatch(r"/stock/([\w:-]{1,40})", path)):
            table.put({"id": f"stock-{found[1]}", "pieces": int(sent["pieces"])})
            return 200, {}
        if method == "POST" and (found := re.fullmatch(r"/stock/([\w:-]{1,40})/take", path)):
            shelf = f"stock-{found[1]}" + (f":{sent['share']}" if sent.get("share") else "")
            return (200, {"sold": True}) if table.take(shelf, int(sent["pieces"])) else (409, {"code": "sold_out"})
    except (KeyError, TypeError, ValueError):
        return 422, {"code": "invalid"}
    return 404, {"code": "not_found"}


_table = None


def main(event, context):
    """AWS Lambda starts here."""
    global _table
    if os.environ.get("BROKEN") == "yes":                      # the drill sets this. The region is "down"
        return {"statusCode": 503, "headers": {"content-type": "application/json"}, "body": '{"code": "broken_on_purpose"}'}
    _table = _table or Table(os.environ["TABLE"])
    http = event["requestContext"]["http"]
    status, answer = handle(_table, http["method"], event.get("rawPath", "/"), event.get("headers", {}), event.get("body", ""), HERE)
    return {"statusCode": status, "headers": {"content-type": "application/json", "cache-control": "no-store"}, "body": json.dumps(answer, default=int)}
