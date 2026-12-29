"""Look at your AWS account like an auditor. It only reads. It changes nothing.

    python aws_audit.py                      your account, region us-east-1
    python aws_audit.py --all-regions        everywhere (slower). Attackers like the regions where you never look
    python aws_audit.py --practice           a pretend account with many mistakes. No AWS account needed
    python aws_audit.py --json > today.json  for the evidence folder

Exit code 1 means: there is something HIGH. So a robot can run it every night.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterator
from datetime import UTC, datetime
from urllib.parse import unquote

import boto3
from botocore.exceptions import BotoCoreError, ClientError

HIGH, MEDIUM, LOW = "HIGH", "MEDIUM", "LOW"
Finding = tuple[str, str, str]                      # how bad, what is wrong, what to do
DANGEROUS_PORTS = {22: "SSH", 3389: "remote desktop", 3306: "MySQL", 5432: "PostgreSQL", 1433: "SQL Server", 6379: "Redis", 9200: "OpenSearch"}
CHECKS: list[tuple[str, bool, callable]] = []


def check(title: str, each_region: bool = False):
    def add(function):
        CHECKS.append((title, each_region, function))
        return function
    return add


def pages(client, call: str, key: str, **options) -> Iterator[dict]:
    for page in client.get_paginator(call).paginate(**options):
        yield from page[key]


def as_list(x) -> list:
    return x if isinstance(x, list) else [x]


def statements(document) -> list[dict]:
    document = json.loads(unquote(document)) if isinstance(document, str) else document or {}
    return [s for s in as_list(document.get("Statement", [])) if s.get("Effect") == "Allow"]


def everything(document) -> bool:
    return any("*" in as_list(s.get("Action", [])) and "*" in as_list(s.get("Resource", [])) for s in statements(document))


# ---- people and keys ----

@check("The root user")
def root_user(s) -> Iterator[Finding]:
    now = s.client("iam").get_account_summary()["SummaryMap"]
    if not now.get("AccountMFAEnabled"):
        yield HIGH, "The root user has no second factor (MFA)", "Sign in as root once, add an authenticator app or a passkey, then put the root password away"
    if now.get("AccountAccessKeysPresent"):
        yield HIGH, "The root user has an access key", "Delete it. Nothing in the world needs a root key"


@check("Users and their keys")
def users(s) -> Iterator[Finding]:
    iam, now = s.client("iam"), datetime.now(UTC)
    for user in pages(iam, "list_users", "Users"):
        name = user["UserName"]
        try:
            iam.get_login_profile(UserName=name)
            if not iam.list_mfa_devices(UserName=name)["MFADevices"]:
                yield HIGH, f"{name} can sign in to the console without a second factor", "Add MFA, or better: use IAM Identity Center"
        except ClientError as error:
            if error.response["Error"]["Code"] != "NoSuchEntity":
                raise
        for key in iam.list_access_keys(UserName=name)["AccessKeyMetadata"]:
            if key["Status"] == "Active":
                days = (now - key["CreateDate"]).days
                last = iam.get_access_key_last_used(AccessKeyId=key["AccessKeyId"])["AccessKeyLastUsed"].get("LastUsedDate")
                if days > 90:
                    yield (HIGH if last else MEDIUM), f"{name} has a key that is {days} days old ({'last used ' + str((now - last).days) + ' days ago' if last else 'never used'})", "Make a new one, change the program, switch the old one off, wait a day, delete it"
        for policy in pages(iam, "list_attached_user_policies", "AttachedPolicies", UserName=name):
            if policy["PolicyName"] == "AdministratorAccess":
                yield MEDIUM, f"{name} is always an administrator", "Give the rights to a role, and take the role only when you need it"


@check("Rights that are too big")
def big_rights(s) -> Iterator[Finding]:
    iam = s.client("iam")
    for policy in pages(iam, "list_policies", "Policies", Scope="Local", OnlyAttached=True):
        if everything(iam.get_policy_version(PolicyArn=policy["Arn"], VersionId=policy["DefaultVersionId"])["PolicyVersion"]["Document"]):
            yield HIGH, f'The policy {policy["PolicyName"]} allows everything on everything ("*" on "*")', "Look into CloudTrail which calls are really used, and allow only those"
    for role in pages(iam, "list_roles", "Roles"):
        name = role["RoleName"]
        if role["Path"].startswith("/aws-service-role/"):
            continue
        for inline in iam.list_role_policies(RoleName=name)["PolicyNames"]:
            if everything(iam.get_role_policy(RoleName=name, PolicyName=inline)["PolicyDocument"]):
                yield HIGH, f'The role {name} may do everything ("*" on "*")', "Allow only what the program needs"
        for st in statements(role["AssumeRolePolicyDocument"]):
            who, only_if = st.get("Principal", {}), json.dumps(st.get("Condition", {}))
            if who == "*" or (isinstance(who, dict) and "*" in as_list(who.get("AWS", []))) and not st.get("Condition"):
                yield HIGH, f"Everybody in the world may become the role {name}", "Name the account or the service in the trust policy"
            github = isinstance(who, dict) and any("token.actions.githubusercontent.com" in a for a in as_list(who.get("Federated", [])))
            if github and (":sub" not in only_if or re.search(r'"repo:\*|:sub": "\*"', only_if)):
                yield HIGH, f"Every repository on GitHub may become the role {name}", "Write your repository and the environment into the condition on token.actions.githubusercontent.com:sub"


# ---- data ----

@check("Buckets")
def buckets(s) -> Iterator[Finding]:
    s3, account = s.client("s3"), s.client("sts").get_caller_identity()["Account"]
    try:
        block = s.client("s3control").get_public_access_block(AccountId=account)["PublicAccessBlockConfiguration"]
    except ClientError:
        block = {}
    if not (block and all(block.values())):
        yield MEDIUM, "The account has no general lock against public buckets", "S3 console, Block Public Access settings for this account, switch on all four"
    for bucket in s3.list_buckets()["Buckets"]:
        name = bucket["Name"]
        try:
            own = all(s3.get_public_access_block(Bucket=name)["PublicAccessBlockConfiguration"].values())
        except ClientError:
            own = False
        try:
            document = json.loads(s3.get_bucket_policy(Bucket=name)["Policy"])
        except ClientError:
            document = {}
        public = any(p == "*" or (isinstance(p, dict) and "*" in as_list(p.get("AWS", []))) for st in statements(document) if not st.get("Condition") for p in [st.get("Principal")])
        if public and not own:
            yield HIGH, f"Everybody in the world can read the bucket {name}", "Is it a public website? Then put CloudFront in front of it. Otherwise remove the policy now, and look who has been there"
        elif not own:
            yield LOW, f"The bucket {name} has no lock against becoming public", "Block Public Access, all four"


@check("Databases", each_region=True)
def databases(s) -> Iterator[Finding]:
    for db in pages(s.client("rds"), "describe_db_instances", "DBInstances"):
        name = db["DBInstanceIdentifier"]
        if db.get("PubliclyAccessible"):
            yield HIGH, f"The database {name} has a public address", "Modify it: not publicly accessible. Programs reach it from inside the network"
        if not db.get("StorageEncrypted"):
            yield MEDIUM, f"The disk of the database {name} is not encrypted", "It cannot be switched on later: make a snapshot, copy it with encryption, restore the copy"
        if not db.get("BackupRetentionPeriod"):
            yield HIGH, f"The database {name} has no backups", "Set the backup retention to at least one day"


# ---- network and servers ----

@check("Firewalls", each_region=True)
def firewalls(s) -> Iterator[Finding]:
    for group in pages(s.client("ec2"), "describe_security_groups", "SecurityGroups"):
        for rule in group["IpPermissions"]:
            if not any(r.get("CidrIp") == "0.0.0.0/0" for r in rule.get("IpRanges", [])) and not any(r.get("CidrIpv6") == "::/0" for r in rule.get("Ipv6Ranges", [])):
                continue
            first, last = rule.get("FromPort", 0), rule.get("ToPort", 65535)
            if rule["IpProtocol"] == "-1":
                yield HIGH, f"The firewall {group['GroupName']} ({group['GroupId']}) is open for everything from everywhere", "Allow only the ports and the addresses that are needed"
                continue
            for port, what in DANGEROUS_PORTS.items():
                if first <= port <= last:
                    yield HIGH, f"The firewall {group['GroupName']} ({group['GroupId']}) opens {what} (port {port}) to the whole internet", "Session Manager instead of SSH; databases only for the firewall of the program"


@check("Servers and disks", each_region=True)
def servers(s) -> Iterator[Finding]:
    ec2 = s.client("ec2")
    for reservation in pages(ec2, "describe_instances", "Reservations"):
        for server in reservation["Instances"]:
            if server["State"]["Name"] not in ("terminated", "shutting-down") and server.get("MetadataOptions", {}).get("HttpTokens") != "required":
                yield HIGH, f"The server {server['InstanceId']} gives its keys to anybody who can make it fetch an address (IMDSv1)", "aws ec2 modify-instance-metadata-options --http-tokens required --instance-id ..."
    loose = [v["VolumeId"] for v in pages(ec2, "describe_volumes", "Volumes") if not v["Encrypted"]]
    if loose:
        yield MEDIUM, f"{len(loose)} disk(s) without encryption: {', '.join(loose[:3])}", "Switch on encryption by default for the region, new disks are then always encrypted"
    if not ec2.get_ebs_encryption_by_default()["EbsEncryptionByDefault"]:
        yield LOW, "New disks are not encrypted by default", "aws ec2 enable-ebs-encryption-by-default"


@check("Functions", each_region=True)
def functions(s) -> Iterator[Finding]:
    aws = s.client("lambda")
    for f in pages(aws, "list_functions", "Functions"):
        name = f["FunctionName"]
        secret = [k for k, v in f.get("Environment", {}).get("Variables", {}).items() if re.search("PASSWORD|SECRET|TOKEN|API_?KEY", k) and v and not v.startswith("/")]
        if secret:
            yield MEDIUM, f"The function {name} has a secret in its settings, readable for everybody who may look at functions: {', '.join(secret)}", "Keep it in Parameter Store (SecureString), and give the function only the name"
        try:
            if aws.get_function_url_config(FunctionName=name)["AuthType"] == "NONE":
                yield LOW, f"Everybody on the internet can call the function {name}", "On purpose? Then it must check the login itself, and it needs a limit for the cost"
        except ClientError as error:
            if error.response["Error"]["Code"] != "ResourceNotFoundException":
                raise


# ---- would we notice? ----

@check("Would we notice an attack?")
def eyes(s) -> Iterator[Finding]:
    trail = s.client("cloudtrail")
    if not any(t.get("IsMultiRegionTrail") and trail.get_trail_status(Name=t["TrailARN"])["IsLogging"] for t in trail.describe_trails()["trailList"]):
        yield MEDIUM, "No CloudTrail that writes down the calls of all regions", "Create one trail for all regions into an own bucket. The first one is free, you pay only a few cents for the storage"
    account = s.client("sts").get_caller_identity()["Account"]
    try:
        budgets = s.client("budgets", region_name="us-east-1").describe_budgets(AccountId=account).get("Budgets", [])
    except ClientError:
        budgets = []
    if not budgets:
        yield MEDIUM, "No budget, so a stolen key could spend money for weeks", "Make a budget of a few dollars with an e-mail (00-start-here)"


# ---- run ----

def audit(session: boto3.Session, regions: list[str]) -> list[dict]:
    out = []
    for title, each_region, function in CHECKS:
        for region in regions if each_region else regions[:1]:
            s = boto3.Session(region_name=region, botocore_session=session._session) if region != session.region_name else session
            try:
                out += [{"how_bad": bad, "area": title, "region": region if each_region else "", "what": what, "do": do} for bad, what, do in function(s)]
            except (ClientError, BotoCoreError) as error:
                code = error.response["Error"]["Code"] if isinstance(error, ClientError) else type(error).__name__
                out.append({"how_bad": "?", "area": title, "region": region if each_region else "", "what": f"I could not look here ({code})", "do": "Your user needs the policy SecurityAudit for this check"})
    return sorted(out, key=lambda f: [HIGH, MEDIUM, "?", LOW].index(f["how_bad"]))


def bad_account(s: boto3.Session) -> None:
    """Fourteen mistakes that auditors really find. Only ever built in the pretend AWS."""
    iam, ec2, s3 = s.client("iam"), s.client("ec2"), s.client("s3")
    iam.create_user(UserName="deploy")
    iam.create_access_key(UserName="deploy")
    iam.attach_user_policy(UserName="deploy", PolicyArn="arn:aws:iam::aws:policy/AdministratorAccess")
    iam.create_user(UserName="arjun")
    iam.create_login_profile(UserName="arjun", Password="Pretend-1234567")
    trust = lambda who, **more: json.dumps({"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": who, "Action": "sts:AssumeRole"} | more]})
    iam.create_role(RoleName="old-agency", AssumeRolePolicyDocument=trust({"AWS": "*"}))
    iam.put_role_policy(RoleName="old-agency", PolicyName="all", PolicyDocument=json.dumps({"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}))
    iam.create_role(RoleName="github-release", AssumeRolePolicyDocument=trust({"Federated": "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com"}, Condition={"StringLike": {"token.actions.githubusercontent.com:sub": "repo:*"}}))
    s3.create_bucket(Bucket="meridian-exports-2023")
    s3.put_bucket_policy(Bucket="meridian-exports-2023", Policy=json.dumps({"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": "*", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::meridian-exports-2023/*"}]}))
    net = ec2.describe_subnets()["Subnets"][0]
    group = ec2.create_security_group(GroupName="test-please-delete", Description="test", VpcId=net["VpcId"])["GroupId"]
    ec2.authorize_security_group_ingress(GroupId=group, IpPermissions=[{"IpProtocol": "tcp", "FromPort": p, "ToPort": p, "IpRanges": [{"CidrIp": "0.0.0.0/0"}]} for p in (22, 5432)])
    ec2.create_volume(AvailabilityZone=net["AvailabilityZone"], Size=8)
    image = ec2.describe_images()["Images"][0]["ImageId"]
    ec2.run_instances(ImageId=image, MinCount=1, MaxCount=1, InstanceType="t3.micro", MetadataOptions={"HttpTokens": "optional"})
    s.client("rds").create_db_instance(DBInstanceIdentifier="reports", DBInstanceClass="db.t4g.micro", Engine="postgres", MasterUsername="reports", MasterUserPassword="pretend-password", AllocatedStorage=20, PubliclyAccessible=True, BackupRetentionPeriod=0)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--region", default="us-east-1")
    p.add_argument("--all-regions", action="store_true")
    p.add_argument("--practice", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if a.practice:
        try:
            from moto import mock_aws
        except ImportError:
            sys.exit('First: pip install "moto[all]"')
        mock_aws(config={"iam": {"load_aws_managed_policies": True}}).start()
        session = boto3.Session("test", "test", region_name=a.region)
        bad_account(session)
    else:
        session = boto3.Session(region_name=a.region)
    try:
        account = session.client("sts").get_caller_identity()["Account"]
    except (ClientError, BotoCoreError) as error:
        sys.exit(f"I cannot reach your AWS account: {error}. Or try: python aws_audit.py --practice")
    others = [r["RegionName"] for r in session.client("ec2").describe_regions()["Regions"] if r["RegionName"] != a.region] if a.all_regions else []
    found = audit(session, [a.region, *others])
    if a.json:
        print(json.dumps({"account": account, "when": datetime.now(UTC).isoformat(timespec="seconds"), "regions": [a.region, *others], "findings": found}, indent=1))
    else:
        print(f"Account {account}, {len(CHECKS)} areas, {1 + len(others)} region(s)\n")
        for f in found:
            print(f"{f['how_bad']:6}  {f['what']}{' [' + f['region'] + ']' if f['region'] and others else ''}\n        -> {f['do']}")
        count = {b: sum(f["how_bad"] == b for f in found) for b in (HIGH, MEDIUM, LOW, "?")}
        print(f"\n{count[HIGH]} high, {count[MEDIUM]} medium, {count[LOW]} low" + (f", {count['?']} areas not visible" if count["?"] else ""))
    sys.exit(any(f["how_bad"] == HIGH for f in found))


if __name__ == "__main__":
    main()
