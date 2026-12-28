"""Test the Lambda function exactly as it will be deployed: the code is read out of the CloudFormation template."""
import json
import re
import textwrap
from pathlib import Path

import boto3
import pytest
from conftest import FakeSource, customer
from moto import mock_aws

from meridian_ingest.export import export, upload

TEMPLATE = Path(__file__).parents[1] / "aws" / "landing.yaml"
BUCKET = "meridian-landing-test"


def function_code() -> str:
    block = re.search(r"ZipFile: \|\n(.*?)\n\n  CheckerLogs:", TEMPLATE.read_text(), re.S)
    return textwrap.dedent(block.group(1))


@pytest.fixture
def world(monkeypatch, tmp_path):
    for name, value in {"AWS_DEFAULT_REGION": "us-east-1", "AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test",
                        "BUCKET": BUCKET, "ENTITIES": "customers,orders"}.items():
        monkeypatch.setenv(name, value)
    with mock_aws():
        s3, sqs, sns = boto3.client("s3"), boto3.client("sqs"), boto3.client("sns")
        s3.create_bucket(Bucket=BUCKET)
        topic = sns.create_topic(Name="alerts")["TopicArn"]
        inbox = sqs.create_queue(QueueName="inbox")["QueueUrl"]
        sns.subscribe(TopicArn=topic, Protocol="sqs", Endpoint="arn:aws:sqs:us-east-1:123456789012:inbox")
        monkeypatch.setenv("TOPIC", topic)
        code: dict = {}
        exec(function_code(), code)
        export(FakeSource(customers=[customer(n) for n in range(1, 8)]), "customers", tmp_path)
        upload(tmp_path, "customers", BUCKET, "2026-11-20", s3)

        def alerts():
            return [json.loads(m["Body"])["Message"] for m in sqs.receive_message(QueueUrl=inbox, MaxNumberOfMessages=10).get("Messages", [])]
        yield code["handler"], s3, alerts


KEY = "landing/customers/dt=2026-11-20/customers.manifest.json"
ARRIVED = {"Records": [{"s3": {"object": {"key": KEY.replace("=", "%3D")}}}]}  # S3 sends keys URL-encoded


def test_a_complete_file_passes(world):
    handler, s3, alerts = world
    [report] = handler(ARRIVED, None)
    assert report["ok"] and report["rows"] == 7
    assert json.load(s3.get_object(Bucket=BUCKET, Key=KEY.replace("landing/", "reports/"))["Body"])["ok"]
    assert alerts() == []


def test_a_changed_file_is_reported(world):
    handler, s3, alerts = world
    import gzip
    s3.put_object(Bucket=BUCKET, Key=KEY.replace("manifest.json", "ndjson.gz"), Body=gzip.compress(b"{}\n"))
    [report] = handler(ARRIVED, None)
    assert not report["ok"] and "checksum" in alerts()[0]


@pytest.mark.parametrize("damage, words", [(b"not a gzip file", "damaged"), (None, "could not be read")])
def test_a_damaged_or_missing_file_is_reported_without_a_crash(world, damage, words):
    handler, s3, alerts = world
    data = KEY.replace("manifest.json", "ndjson.gz")
    if damage:
        s3.put_object(Bucket=BUCKET, Key=data, Body=damage)
    else:
        s3.delete_object(Bucket=BUCKET, Key=data)
    [report] = handler(ARRIVED, None)
    assert words in report["problems"][0] and words in alerts()[0]


def test_the_morning_check_notices_silence(world):
    handler, _, alerts = world
    assert handler({"check": "freshness", "day": "2026-11-20"}, None)["missing"] == ["orders"]
    assert alerts() == ["No export for 2026-11-20: orders"]
