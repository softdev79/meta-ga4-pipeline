"""The worker from the template and the burst.py tool, against a simulated AWS."""
import json
from pathlib import Path

import boto3
import moto
import pytest
import yaml
from botocore.stub import Stubber

import burst


class Loader(yaml.SafeLoader):
    pass


Loader.add_multi_constructor("!", lambda loader, tag, node: None)
TEMPLATE = yaml.load((Path(__file__).parent.parent / "aws" / "burst.yaml").read_text(), Loader)["Resources"]


@pytest.fixture
def aws(monkeypatch, tmp_path):
    for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.setenv(name, "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    monkeypatch.delenv("AWS_ENDPOINT_URL", raising=False)
    monkeypatch.setattr(burst, "TICKETS", tmp_path / "tickets.json")
    with moto.mock_aws():
        sqs = boto3.client("sqs")
        failed = sqs.create_queue(QueueName="failed")["QueueUrl"]
        arn = sqs.get_queue_attributes(QueueUrl=failed, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
        inbox = sqs.create_queue(QueueName="inbox", Attributes={"VisibilityTimeout": "0", "RedrivePolicy": json.dumps({"deadLetterTargetArn": arn, "maxReceiveCount": 3})})["QueueUrl"]
        table = {k: v for k, v in TEMPLATE["Orders"]["Properties"].items()}
        boto3.client("dynamodb").create_table(TableName="orders", **table)
        yield {"Inbox": inbox, "Failed": failed, "Table": "orders"}


@pytest.fixture
def worker(aws, monkeypatch):
    monkeypatch.setenv("TABLE", "orders")
    monkeypatch.setenv("WORK_SECONDS", "0")
    space = {}
    exec(TEMPLATE["Worker"]["Properties"]["Code"]["ZipFile"], space)
    sqs = boto3.client("sqs")

    def run() -> None:
        """What AWS does for us: take ten messages, call the function, delete what did not fail."""
        while messages := sqs.receive_message(QueueUrl=aws["Inbox"], MaxNumberOfMessages=10).get("Messages"):
            bad = {f["itemIdentifier"] for f in space["handler"]({"Records": [{"messageId": m["MessageId"], "body": m["Body"]} for m in messages]}, None)["batchItemFailures"]}
            for m in messages:
                if m["MessageId"] not in bad:
                    sqs.delete_message(QueueUrl=aws["Inbox"], ReceiptHandle=m["ReceiptHandle"])
    return run


def test_every_message_twice_is_still_one_order(aws, worker):
    tickets = burst.send(aws, 45, 0, twice=True)
    assert burst.depth(aws) == (90, 0) and not burst.check(aws)
    worker()
    assert burst.saved(aws) == set(tickets) and burst.check(aws) and burst.depth(aws) == (0, 0)


def test_a_broken_order_does_not_block_the_others(aws, worker):
    good = burst.send(aws, 9, 0)
    for body in ('{"ticket": "bad", "total_paise": -5}', "not even json"):
        boto3.client("sqs").send_message(QueueUrl=aws["Inbox"], MessageBody=body)
    worker()
    assert burst.saved(aws) == set(good)
    assert len(burst.failed(aws)) == 2 and len(burst.failed(aws)) == 2  # looking does not remove them


def test_failed_orders_can_go_back(monkeypatch):
    """The simulated AWS does not know this call yet, so we check our request against the official description of the API."""
    sqs = boto3.client("sqs", region_name="us-east-1", aws_access_key_id="x", aws_secret_access_key="x")
    monkeypatch.setattr(burst.boto3, "client", lambda name: sqs)
    with Stubber(sqs) as stub:
        stub.add_response("get_queue_attributes", {"Attributes": {"QueueArn": "arn:aws:sqs:us-east-1:1:failed"}})
        stub.add_response("start_message_move_task", {"TaskHandle": "h"}, {"SourceArn": "arn:aws:sqs:us-east-1:1:failed"})
        burst.again({"Failed": "https://queue"})
        stub.assert_no_pending_responses()


def test_watch_stops_when_the_queue_is_empty(aws, worker, capsys):
    burst.send(aws, 10, 0)
    worker()
    burst.watch(aws, pause=0)
    assert "The queue is empty" in capsys.readouterr().out
