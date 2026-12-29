"""The case can be solved with nothing but the evidence, and contain.py does what it says.   python -m pytest -q"""
import csv
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import boto3
import contain
import drill
import pytest
from moto import mock_aws


@pytest.fixture
def case(tmp_path, monkeypatch):
    monkeypatch.setattr(drill, "CASE", tmp_path / "case")
    drill.write_case()
    return tmp_path / "case"


def say(capsys, monkeypatch, *words) -> str:
    monkeypatch.setattr(sys, "argv", ["drill.py", *map(str, words)])
    drill.main()
    return capsys.readouterr().out


def test_a_careful_reader_finds_every_answer(case, capsys, monkeypatch):
    calls = [json.loads(line) for line in (case / "cloudtrail.jsonl").read_text().splitlines()]
    name = lambda c: c["userIdentity"].get("userName")
    normal = {c["sourceIPAddress"] for c in calls if c["eventTime"] < "2026-12-16T12"}
    strange = [c for c in calls if c["sourceIPAddress"] not in normal]
    assert {name(c) for c in strange} == {"report-export"}
    first = strange[0]
    pushed = datetime(2026, 12, 16, 18, 52) - timedelta(hours=5, minutes=30)
    started = datetime.fromisoformat(first["eventTime"][:-1])
    files = [c["requestParameters"]["key"] for c in strange if c["eventName"] == "GetObject"]
    private = [f for f in files if "customers" in f]
    with (case / "customers-2023-11.csv").open(encoding="utf-8") as f:
        people = {row["customer_no"] for row in csv.DictReader(f) if not row["email"].endswith("@meridian.example")}
    servers = [c for c in strange if c["eventName"] == "RunInstances" and "errorCode" not in c]
    visits = [line.split() for line in (case / "web-access.log").read_text().splitlines()]
    loud = Counter(v[0] for v in visits if v[8] == "404").most_common(1)[0][0]
    inside = any(v[0] == first["sourceIPAddress"] and v[8] == "200" for v in visits)
    answers = [first["userIdentity"]["accessKeyId"], first["sourceIPAddress"], f"{started:%H:%M}", (started - pushed).seconds // 60, private[0], len(people),
               next(c["eventName"] for c in strange if c.get("errorCode") and c["eventSource"].startswith("cloudtrail")), sum(len(c["responseElements"]["instancesSet"]["items"]) for c in servers),
               ", ".join(c["awsRegion"] for c in servers), next(c["responseElements"]["accessKey"]["accessKeyId"] for c in strange if c["eventName"] == "CreateAccessKey"), loud, "yes" if inside else "no", "the nightly export", "12:25"]
    assert len(answers) == len(drill.QUESTIONS)
    for n, answer in enumerate(answers, 1):
        assert say(capsys, monkeypatch, "check", n, answer).startswith("Right."), (n, answer)
    assert "14 of 14 right" in say(capsys, monkeypatch, "progress")


def test_a_wrong_answer_is_wrong(case, capsys, monkeypatch):
    for n, wrong in [(2, "203.0.113.77"), (4, "339"), (6, "1184"), (8, "18"), (10, drill.KEY), (12, "yes")]:
        assert say(capsys, monkeypatch, "check", n, wrong).startswith("No.")


def test_the_case_is_the_same_for_everybody(case):
    before = {f.name: f.read_bytes() for f in case.iterdir()}
    drill.write_case()
    assert before == {f.name: f.read_bytes() for f in case.iterdir()}


@pytest.fixture
def aws(monkeypatch, tmp_path):
    for k, v in {"AWS_ACCESS_KEY_ID": "x", "AWS_SECRET_ACCESS_KEY": "x", "AWS_DEFAULT_REGION": "us-east-1"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.delenv("AWS_ENDPOINT_URL", raising=False)
    monkeypatch.setattr(contain, "JOURNAL", tmp_path / "runs/journal.txt")
    with mock_aws():
        yield


def run(monkeypatch, *words) -> None:
    monkeypatch.setattr(sys, "argv", ["contain.py", *words])
    contain.main()


def test_user_loses_both_keys_but_nothing_is_deleted(aws, monkeypatch):
    iam = boto3.client("iam")
    iam.create_user(UserName="report-export")
    for _ in range(2):
        iam.create_access_key(UserName="report-export")
    states = lambda: [k["Status"] for k in iam.list_access_keys(UserName="report-export")["AccessKeyMetadata"]]
    run(monkeypatch, "user", "report-export")
    assert states() == ["Active", "Active"], "without --really nothing happens"
    run(monkeypatch, "user", "report-export", "--really")
    assert states() == ["Inactive", "Inactive"]
    assert iam.get_user_policy(UserName="report-export", PolicyName=contain.NAME)["PolicyDocument"]["Statement"][0]["Effect"] == "Deny"
    assert len(contain.JOURNAL.read_text().splitlines()) == 3


def test_role_keeps_working_with_new_keys(aws, monkeypatch):
    iam = boto3.client("iam")
    iam.create_role(RoleName="shop", AssumeRolePolicyDocument="{}")
    run(monkeypatch, "role", "shop", "--really")
    rule = iam.get_role_policy(RoleName="shop", PolicyName=contain.NAME)["PolicyDocument"]["Statement"][0]
    assert rule["Effect"] == "Deny" and "DateLessThan" in rule["Condition"], "a deny without a date would stop the shop"


def test_server_is_alone_and_its_disks_are_copied(aws, monkeypatch):
    ec2 = boto3.client("ec2", region_name="sa-east-1")
    image = ec2.describe_images()["Images"][0]["ImageId"]
    box = ec2.run_instances(ImageId=image, MinCount=1, MaxCount=1, InstanceType="t3.micro")["Instances"][0]["InstanceId"]
    for _ in range(2):                                    # a second time must not hurt
        run(monkeypatch, "server", box, "--region", "sa-east-1", "--really")
    now = ec2.describe_instances(InstanceIds=[box])["Reservations"][0]["Instances"][0]
    walls = ec2.describe_security_groups(GroupIds=[g["GroupId"] for g in now["SecurityGroups"]])["SecurityGroups"]
    assert [w["GroupName"] for w in walls] == [contain.NAME] and not walls[0]["IpPermissions"] and not walls[0]["IpPermissionsEgress"]
    assert now["State"]["Name"] == "running", "a server that is switched off has forgotten what was in its memory"
    assert ec2.describe_snapshots(OwnerIds=["self"], Filters=[{"Name": "tag:do-not-delete", "Values": ["evidence"]}])["Snapshots"]


def test_a_name_that_does_not_exist(aws, monkeypatch):
    with pytest.raises(SystemExit, match="AWS says no"):
        run(monkeypatch, "user", "nobody", "--really")


def test_help_works_without_aws():
    out = subprocess.run([sys.executable, str(Path(contain.__file__)), "--help"], capture_output=True, text=True, check=True).stdout
    assert "--really" in out
