"""AWS Lambda entry points. One zip, two functions:

    handler.agent       the web service, and every 15 minutes the job that finishes approved refunds
    handler.partners    SwiftShip and DeskPoint, the two invented partner companies
"""
from __future__ import annotations

import json
import os

import boto3
from mangum import Mangum

SECRETS = {"/meridian/jwt-secret": "MERIDIAN_JWT_SECRET", "/meridian/demo-password": "MERIDIAN_DEMO_PASSWORD",
           "/meridian/swiftship-key": "SWIFTSHIP_KEY", "/meridian/deskpoint-secret": "DESKPOINT_SECRET"}
_ready: dict = {}  # built once, then kept while this copy of the function stays warm


def load_secrets() -> None:
    """The function's settings page shows every normal variable to everybody who can open it. So secrets are read here, at the start."""
    answer = boto3.client("ssm").get_parameters(Names=list(SECRETS), WithDecryption=True)
    if answer["InvalidParameters"]:
        raise RuntimeError(f"Missing in Parameter Store: {', '.join(answer['InvalidParameters'])}. Run Module 3's stack and aws/deploy.sh first.")
    for p in answer["Parameters"]:
        os.environ[SECRETS[p["Name"]]] = p["Value"]


def agent(event: dict, context) -> dict:
    if "agent" not in _ready:
        load_secrets()
        from agent.api import create_app
        from agent.config import Settings
        from agent.service import Agent
        _ready["agent"] = Agent.create(Settings())
        _ready["web"] = Mangum(create_app(_ready["agent"]), lifespan="off")  # translates a Lambda event into a normal web request
    if event.get("job") == "finish-refunds":
        looked_at = _ready["agent"].refunds.go_on_with_all()
        print(json.dumps({"kind": "job", "looked_at": looked_at}))
        return {"looked_at": looked_at}
    return _ready["web"](event, context)


def partners(event: dict, context) -> dict:
    if "partners" not in _ready:
        load_secrets()
        from mocks.__main__ import find_order
        from mocks.app import create
        _ready["partners"] = Mangum(create(find_order), lifespan="off")
    return _ready["partners"](event, context)
