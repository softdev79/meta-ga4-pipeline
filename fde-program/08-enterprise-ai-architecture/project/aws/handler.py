"""The gateway on AWS Lambda. Settings and keys come from Parameter Store, the numbers go to DynamoDB, the log lines become metrics."""
from __future__ import annotations

import json
import os

import boto3
from mangum import Mangum

from gateway.__main__ import watch
from gateway.api import create_app
from gateway.core import Gateway
from gateway.registry import open_registry
from gateway.store import open_store

KEYS = "/meridian/gateway/keys/"
_gateway = _web = None  # kept while this copy of the function stays warm


def keys() -> dict[str, str]:
    pages = boto3.client("ssm").get_paginator("get_parameters_by_path").paginate(Path=KEYS, WithDecryption=True)
    found = {p["Name"].removeprefix(KEYS): p["Value"] for page in pages for p in page["Parameters"]}
    if not found:  # without keys the gateway would be open to everybody
        raise RuntimeError(f"No keys below {KEYS}. Run aws/deploy.sh again.")
    return found


def handler(event: dict, context) -> dict:
    global _gateway, _web
    if _gateway is None:
        _gateway = Gateway(open_registry(), open_store())
    if event.get("job") == "watch":
        results = watch(_gateway)
        for line in results:
            print(json.dumps(line))
        return {"checked": len(results), "worse": [r["model"] for r in results if r["worse"]]}
    if _web is None:
        _web = Mangum(create_app(_gateway, keys()), lifespan="off")
    return _web(event, context)


os.environ.setdefault("GATEWAY_FEATURES", "/meridian/gateway/features")
