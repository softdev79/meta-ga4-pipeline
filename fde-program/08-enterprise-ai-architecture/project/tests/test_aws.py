import json

import boto3
import pytest
from moto import mock_aws

from conftest import ask

FEATURES = "/meridian/gateway/features"


@pytest.fixture
def cloud(monkeypatch):
    from gateway.registry import PROJECT
    monkeypatch.setenv("GATEWAY_FEATURES", FEATURES)
    monkeypatch.setenv("GATEWAY_TABLE", "usage")
    with mock_aws():
        boto3.client("dynamodb").create_table(TableName="usage", BillingMode="PAY_PER_REQUEST", KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}, {"AttributeName": "sk", "KeyType": "RANGE"}],
                                              AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}, {"AttributeName": "sk", "AttributeType": "S"}])
        ssm = boto3.client("ssm")
        ssm.put_parameter(Name=FEATURES, Type="String", Value=(PROJECT / "features.json").read_text())
        yield ssm


def event(path: str, body: dict | None = None, key: str = "") -> dict:
    return {"version": "2.0", "rawPath": path, "rawQueryString": "", "headers": {"content-type": "application/json", "authorization": f"Bearer {key}", "host": "x"},
            "requestContext": {"http": {"method": "POST" if body else "GET", "path": path, "sourceIp": "1.2.3.4", "protocol": "HTTP/1.1"}, "domainName": "x", "stage": "$default"},
            "body": json.dumps(body) if body else None, "isBase64Encoded": False}


def test_the_whole_function(cloud, capsys):
    import handler
    handler._gateway = handler._web = None
    with pytest.raises(RuntimeError, match="No keys"):      # better no gateway than an open one
        handler.handler(event("/healthz"), None)
    cloud.put_parameter(Name="/meridian/gateway/keys/copilot", Type="SecureString", Value="k1")
    assert handler.handler(event("/healthz"), None)["statusCode"] == 200
    assert handler.handler(event("/model/copilot/converse", ask("x"), "wrong"), None)["statusCode"] == 403
    for _ in range(2):
        assert handler.handler(event("/model/copilot/converse", ask("x"), "k1"), None)["statusCode"] == 200
    row = handler._gateway.store.rows()[0]
    assert (row["feature"], row["answers"], row["from_cache"]) == ("copilot", 2, 1) and 0 < handler._gateway.store.spent("copilot") < 0.001
    assert '"kind": "model_call"' in capsys.readouterr().out

    from gateway.providers import Pretend
    handler._gateway.providers["pretend"] = Pretend(sleep=lambda s: None)
    handler._gateway.store.save_score("mini-1", 1.0, [])     # as if it had been perfect before
    assert handler.handler({"job": "watch"}, None) == {"checked": 2, "worse": ["mini-1"]}


def test_a_rollout_from_the_terminal_reaches_the_function(cloud, monkeypatch):
    from gateway.registry import open_registry
    here, there = open_registry(), open_registry()
    here.scores = there.scores = lambda model: 0.9
    here.canary("copilot", "mini-2", 25)
    assert there.features["copilot"]["candidate"] is None        # up to 20 seconds old
    there.stamp -= 21
    assert there.features["copilot"]["candidate"] == "mini-2"
    assert len(cloud.get_parameter_history(Name=FEATURES)["Parameters"]) == 2


def test_real_models_are_called_with_their_id(monkeypatch):
    from botocore.stub import Stubber

    from gateway.providers import Bedrock, ModelDown
    real = Bedrock()
    real._client = boto3.client("bedrock-runtime")
    model, body = {"id": "amazon.nova-micro-v1:0"}, ask("hello", "person-1", inferenceConfig={"maxTokens": 50})
    with Stubber(real._client) as stub:
        stub.add_response("converse", {"output": {"message": {"role": "assistant", "content": [{"text": "hi"}]}}, "stopReason": "end_turn", "usage": {"inputTokens": 1, "outputTokens": 1, "totalTokens": 2}, "metrics": {"latencyMs": 1}},
                          {"modelId": "amazon.nova-micro-v1:0", "messages": body["messages"], "inferenceConfig": {"maxTokens": 50}})
        assert real.converse("nova-micro", model, body)["output"]["message"]["content"][0]["text"] == "hi"
        stub.add_client_error("converse", "ThrottlingException")
        with pytest.raises(ModelDown):
            real.converse("nova-micro", model, body)
