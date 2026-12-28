"""The three ways in: the web service, MCP, and AWS."""
import json
import time

import anyio
import boto3
import jwt
import pytest
from botocore.stub import ANY, Stubber
from fastapi.testclient import TestClient
from mcp import Client

from agent import sandbox
from agent.api import create_app
from agent.brains import BedrockBrain
from agent.mcp_server import Tokens, build
from agent.tools import tools

LATE = "Order 126 was three days late, please prepare the refund"


def token(settings, name="sofia", role="support"):
    return jwt.encode({"sub": name, "role": role, "iss": "meridian", "exp": time.time() + 60}, settings.jwt_secret, algorithm="HS256")


def test_the_dashboard_contract(agent, settings):
    web = TestClient(create_app(agent))
    assert web.get("/agent/health").json()["status"] == "ok"
    assert web.post("/agent/chat", json={"message": "hi"}).status_code == 401
    web.headers["Authorization"] = f"Bearer {token(settings)}"
    answer = web.post("/agent/chat", json={"message": LATE, "thread_id": None}).json()
    assert {"thread_id", "reply", "citations", "steps", "pending_approval"} == answer.keys() and answer["steps"][0].keys() == {"tool", "summary"}
    waiting = web.get("/agent/approvals").json()
    assert {"id", "order_id", "amount_paise", "reason", "evidence", "policy", "requested_at"} <= waiting[0].keys() and waiting[0]["amount_paise"] == 40_990
    assert web.post(f"/agent/approvals/{waiting[0]['id']}", json={"decision": "approve"}).json()["status"] == "paid"
    assert web.post(f"/agent/approvals/{waiting[0]['id']}", json={"decision": "approve"}).status_code == 409
    assert web.get("/agent/audit/126").status_code == 403
    web.headers["Authorization"] = f"Bearer {token(settings, 'priya', 'manager')}"
    assert len(web.get("/agent/audit/126").json()) == 6
    web.headers["Authorization"] = f"Bearer {token(settings, 'arjun', 'ops')}"
    assert web.get("/agent/approvals").json() == [] and web.post(f"/agent/approvals/{waiting[0]['id']}", json={"decision": "approve"}).status_code == 403


def test_a_message_limit_protects_the_budget(settings):
    from dataclasses import replace
    web = TestClient(create_app(sandbox.create(replace(settings, messages_per_minute=2))), headers={"Authorization": f"Bearer {token(settings)}"})
    assert [web.post("/agent/chat", json={"message": "Where is order 121?"}).status_code for _ in range(3)] == [200, 200, 429]


def test_another_program_uses_the_tools_through_mcp(agent, sofia):
    async def other_program():
        async with Client(build(agent, lambda: sofia)) as client:
            offered = {t.name: t for t in (await client.list_tools()).tools}
            assert offered.keys() == tools().keys() and not offered["request_refund"].annotations.read_only_hint
            assert offered["get_order"].input_schema["required"] == ["order_id"]
            order = json.loads((await client.call_tool("get_order", {"order_id": 126})).content[0].text)
            asked = json.loads((await client.call_tool("request_refund", {"order_id": 126, "reason": "late_delivery"})).content[0].text)
            assert "₹2,000" in (await client.read_resource("meridian://refund-rules")).contents[0].text
            assert "126" in (await client.get_prompt("late_parcel", {"order_id": "126"})).messages[0].content.text
            return order, asked
    order, asked = anyio.run(other_program)
    assert order["status"] == "delivered" and asked["amount"] == "₹409.90"
    assert agent.systems.backend.refunds == {} and len(agent.refunds.waiting()) == 1  # also here: a person decides


def test_the_mcp_server_on_the_network_checks_the_login(settings):
    check = lambda t: anyio.run(Tokens(settings.jwt_secret).verify_token, t)
    assert check("rubbish") is None and check(token(settings)).client_id == "sofia"


def test_bedrock_speaks_our_language(settings, monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    client = boto3.client("bedrock-runtime", region_name="us-east-1")
    first = [{"text": "I will look."}, {"toolUse": {"toolUseId": "t1", "name": "get_order", "input": {"order_id": 121}}}]
    usage = {"usage": {"inputTokens": 900, "outputTokens": 30, "totalTokens": 930}, "metrics": {"latencyMs": 500}}
    with Stubber(client) as stub:
        stub.add_response("converse", {"output": {"message": {"role": "assistant", "content": first}}, "stopReason": "tool_use", **usage}, {
            "modelId": "amazon.nova-lite-v1:0", "system": ANY, "messages": [{"role": "user", "content": [{"text": "Where is order 121?"}]}], "inferenceConfig": ANY, "toolConfig": ANY})
        stub.add_response("converse", {"output": {"message": {"role": "assistant", "content": [{"text": "It is shipped."}]}}, "stopReason": "end_turn", **usage}, {
            "modelId": ANY, "system": ANY, "inferenceConfig": ANY, "toolConfig": ANY, "messages": [
                {"role": "user", "content": [{"text": "Where is order 121?"}]}, {"role": "assistant", "content": first},
                {"role": "user", "content": [{"toolResult": {"toolUseId": "t1", "content": [{"json": ANY}]}}]}]})
        agent = sandbox.create(settings, BedrockBrain(settings, client))
        from agent.auth import Person
        answer = agent.chat(Person("sofia", "support"), "Where is order 121?")
    assert answer["reply"] == "It is shipped." and answer["steps"][0]["tool"] == "get_order"


def test_the_same_workflow_on_dynamodb(settings, sofia, monkeypatch):
    moto = pytest.importorskip("moto")
    for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.setenv(name, "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    monkeypatch.delenv("AWS_ENDPOINT_URL", raising=False)
    from langgraph_checkpoint_aws import DynamoDBSaver

    from agent.store import DynamoStore
    with moto.mock_aws():
        for table, keys in (("work", ("pk", "sk")), ("threads", ("PK", "SK"))):
            boto3.client("dynamodb").create_table(TableName=table, BillingMode="PAY_PER_REQUEST", AttributeDefinitions=[{"AttributeName": k, "AttributeType": "S"} for k in keys],
                                                  KeySchema=[{"AttributeName": keys[0], "KeyType": "HASH"}, {"AttributeName": keys[1], "KeyType": "RANGE"}])
        make = lambda: sandbox.create(settings, store=DynamoStore("work", "us-east-1"), saver=DynamoDBSaver("threads", region_name="us-east-1", ttl_seconds=3600, consistent_read=True))
        request = make().chat(sofia, LATE)["pending_approval"]["id"]
        assert "already asked" in make().chat(sofia, LATE)["reply"]
        later = make()  # a new copy of the Lambda function
        assert later.refunds.decide(sofia, request, "approve")["status"] == "paid" and not later.store.change(request, "waiting", "approved")
        assert [line["kind"] for line in later.store.story(126)][-2:] == ["approved", "paid"]
        assert make().chat(sofia, LATE)["pending_approval"]["id"] != request  # finished, so a new request is possible (here with a fresh sandbox order)
