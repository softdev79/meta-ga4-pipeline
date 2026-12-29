import json

import boto3
import pytest
import restore_drill
from moto import mock_aws


@pytest.fixture
def rds(monkeypatch, tmp_path):
    for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.setenv(name, "test")
    monkeypatch.setattr(restore_drill, "NOTES", tmp_path / "notes.json")
    monkeypatch.setattr(restore_drill.time, "sleep", lambda _: None)
    with mock_aws():
        ec2, client = boto3.client("ec2", "us-east-1"), boto3.client("rds", "us-east-1")
        nets = ec2.describe_subnets()["Subnets"][:2]
        group = ec2.create_security_group(GroupName="db", Description="db", VpcId=nets[0]["VpcId"])["GroupId"]
        client.create_db_subnet_group(DBSubnetGroupName="meridian-live", DBSubnetGroupDescription="x", SubnetIds=[n["SubnetId"] for n in nets])
        client.create_db_instance(DBInstanceIdentifier="meridian-live", DBInstanceClass="db.t4g.micro", Engine="postgres", AllocatedStorage=20, MasterUsername="meridian",
                                  MasterUserPassword="only-for-the-test", BackupRetentionPeriod=1, DBSubnetGroupName="meridian-live", VpcSecurityGroupIds=[group])
        client.group = group
        yield client


def test_the_copy_lands_next_to_the_real_one_with_the_same_firewall(rds, capsys):
    restore_drill.run(rds, 15)
    copy = restore_drill.find(rds, restore_drill.COPY)
    assert copy["DBInstanceStatus"] == "available" and [g["VpcSecurityGroupId"] for g in copy["VpcSecurityGroups"]] == [rds.group]
    assert restore_drill.find(rds, "meridian-live") and "minutes" in json.loads(restore_drill.NOTES.read_text())
    assert copy["Endpoint"]["Address"] in capsys.readouterr().out


def test_clean_deletes_only_the_copy(rds):
    restore_drill.run(rds, 15)
    restore_drill.clean(rds)
    assert restore_drill.find(rds, restore_drill.COPY) is None and restore_drill.find(rds, "meridian-live")
    restore_drill.clean(rds)                         # a second time does no harm


def test_two_drills_at_the_same_time_are_refused(rds):
    restore_drill.run(rds, 15)
    with pytest.raises(SystemExit, match="exists already"):
        restore_drill.run(rds, 15)


def test_the_plan_says_how_exposed_we_are(rds, capsys):
    restore_drill.plan(rds)
    assert "ONE copy" in capsys.readouterr().out
