import json
from datetime import UTC, datetime, timedelta

import aws_audit
import boto3
import pytest
from moto import mock_aws


@pytest.fixture
def aws():
    with mock_aws(config={"iam": {"load_aws_managed_policies": True}}):
        yield boto3.Session("test", "test", region_name="us-east-1")


def texts(session, regions=("us-east-1",)) -> list[str]:
    return [f"{f['how_bad']} {f['what']}" for f in aws_audit.audit(session, list(regions))]


def test_every_mistake_of_the_practice_account_is_found(aws):
    aws_audit.bad_account(aws)
    found = "\n".join(texts(aws))
    for words in ("root user has no second factor", "arjun can sign in", "deploy is always an administrator", "Everybody in the world may become the role old-agency", "The role old-agency may do everything",
                  "Every repository on GitHub", "can read the bucket meridian-exports-2023", "opens SSH (port 22)", "opens PostgreSQL (port 5432)", "IMDSv1", "disk(s) without encryption",
                  "database reports has a public address", "database reports has no backups", "database reports is not encrypted", "No CloudTrail", "No budget"):
        assert words in found, words
    assert "?" not in {line[0] for line in found.splitlines()}


def test_an_empty_account_has_nothing_high_except_the_root_user(aws):
    assert [t for t in texts(aws) if t.startswith("HIGH")] == ["HIGH The root user has no second factor (MFA)"]


def test_good_things_are_not_reported(aws):
    iam, s3 = aws.client("iam"), aws.client("s3")
    iam.create_role(RoleName="release", AssumeRolePolicyDocument=json.dumps({"Statement": [{"Effect": "Allow", "Action": "sts:AssumeRoleWithWebIdentity", "Principal": {"Federated": "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com"},
                    "Condition": {"StringEquals": {"token.actions.githubusercontent.com:sub": ["repo:you/shop:environment:live"]}}}]}))
    s3.create_bucket(Bucket="closed")
    s3.put_public_access_block(Bucket="closed", PublicAccessBlockConfiguration=dict.fromkeys(("BlockPublicAcls", "IgnorePublicAcls", "BlockPublicPolicy", "RestrictPublicBuckets"), True))
    found = "\n".join(texts(aws))
    assert "release" not in found and "closed" not in found


def test_an_old_key_is_found(aws, monkeypatch):
    aws.client("iam").create_user(UserName="deploy")
    aws.client("iam").create_access_key(UserName="deploy")

    class Later(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.now(UTC) + timedelta(days=120)
    monkeypatch.setattr(aws_audit, "datetime", Later)
    assert any("deploy has a key that is 120 days old (never used)" in t for t in texts(aws))


def test_a_mistake_in_another_region_is_found(aws):
    group = aws.client("ec2", "ap-south-1").create_security_group(GroupName="forgotten", Description="x")["GroupId"]
    aws.client("ec2", "ap-south-1").authorize_security_group_ingress(GroupId=group, IpPermissions=[{"IpProtocol": "-1", "IpRanges": [{"CidrIp": "0.0.0.0/0"}]}])
    assert not any("forgotten" in t for t in texts(aws)) and any("forgotten" in t for t in texts(aws, ["us-east-1", "ap-south-1"]))


def test_no_right_to_look_is_said_and_not_hidden(aws, monkeypatch):
    from botocore.exceptions import ClientError

    def forbidden(_):
        raise ClientError({"Error": {"Code": "AccessDenied"}}, "ListUsers")
        yield
    monkeypatch.setattr(aws_audit, "CHECKS", [("Users", False, forbidden)])
    assert texts(aws) == ["? I could not look here (AccessDenied)"]
