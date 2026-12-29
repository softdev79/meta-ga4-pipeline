"""Runs the AWS helpers against moto, a fake AWS that lives in memory. No account needed, nothing is charged."""
import boto3
import pytest
from moto import mock_aws
from moto.backends import get_backend

import doctor
import leftovers


@pytest.fixture(autouse=True)
def fake_aws(monkeypatch):
    for key in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN"):
        monkeypatch.setenv(key, "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    for service in ("ec2", "elbv2", "rds", "elasticache", "eks", "secretsmanager", "ssm", "cloudformation"):
        get_backend(service)  # load the fakes up front: loading them from several threads at once can deadlock
    with mock_aws():
        yield


def test_clean_account_has_no_leftovers(capsys):
    assert leftovers.main([]) == 0
    assert "Nothing found" in capsys.readouterr().out


def test_forgotten_things_are_found_with_a_price_and_a_command(capsys):
    ec2 = boto3.client("ec2")
    image = ec2.describe_images()["Images"][0]["ImageId"]
    ec2.run_instances(ImageId=image, InstanceType="t3.small", MinCount=1, MaxCount=1)
    ec2.allocate_address(Domain="vpc")
    boto3.client("rds").create_db_instance(DBInstanceIdentifier="forgotten", DBInstanceClass="db.t4g.micro",
                                           Engine="postgres", AllocatedStorage=20, MasterUsername="fde",
                                           MasterUserPassword="only-in-memory")
    assert leftovers.main([]) == 1
    out = capsys.readouterr().out
    assert "RDS postgres db.t4g.micro" in out and "EC2 t3.small (running)" in out and "Elastic IP" in out
    assert "aws ec2 terminate-instances --instance-ids i-" in out and "--region us-east-1" in out


def test_stopped_instance_costs_only_its_disk():
    ec2 = boto3.client("ec2")
    image = ec2.describe_images()["Images"][0]["ImageId"]
    made = ec2.run_instances(ImageId=image, InstanceType="t3.micro", MinCount=1, MaxCount=1)["Instances"][0]
    ec2.stop_instances(InstanceIds=[made["InstanceId"]])
    rows, _ = leftovers.scan("us-east-1")
    cost = {what.split()[0]: monthly for _, what, _, monthly, _ in rows}
    assert cost["EC2"] == 0 and cost["EBS"] > 0


def test_doctor_asks_for_a_budget_then_is_happy(capsys):
    session = boto3.Session(region_name="us-east-1")
    assert doctor.check_budget(session)[0][0] == doctor.BAD
    account = session.client("sts").get_caller_identity()["Account"]
    session.client("budgets").create_budget(AccountId=account, Budget={
        "BudgetName": "fde-zero-spend", "BudgetType": "COST", "TimeUnit": "MONTHLY",
        "BudgetLimit": {"Amount": "1", "Unit": "USD"}})
    assert doctor.check_budget(session)[0][0] == doctor.OK
    assert doctor.check_network(session)[0][0] == doctor.OK


def test_doctor_reads_plan_and_credits():
    class FakeSession:
        def client(self, name, **_):
            assert name == "freetier"
            return self

        def get_account_plan_state(self):
            from datetime import datetime
            return {"accountPlanType": "FREE", "accountPlanStatus": "ACTIVE",
                    "accountPlanRemainingCredits": {"amount": 118.4, "unit": "USD"},
                    "accountPlanExpirationDate": datetime(2027, 6, 1)}

    level, text = doctor.check_plan(FakeSession())[0]
    assert level == doctor.OK and "118.40 USD" in text and "01 Jun 2027" in text
