"""Stop an attacker without destroying the evidence.

    python contain.py user report-export                      what would be done (nothing happens)
    python contain.py user report-export --really             do it
    python contain.py role meridian-live-server --really      throw out everybody who uses this role now, the server gets new keys by itself
    python contain.py server i-0abc --region sa-east-1        cut a server off, but keep its disks

Every step goes into runs/journal.txt with its time. You will need that for the report.
Order matters: first the keys (they reach everything), then the servers, then look for what they left behind.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

NAME = "meridian-quarantine"
JOURNAL = Path(__file__).resolve().parent / "runs/journal.txt"
NOTHING = {"Version": "2012-10-17", "Statement": [{"Effect": "Deny", "Action": "*", "Resource": "*"}]}


class Steps:
    """Says what it does, and does it only with --really."""

    def __init__(self, really: bool) -> None:
        self.really = really

    def __call__(self, text: str, call, **arguments):
        if not self.really:
            print(f"WOULD  {text}")
            return None
        answer = call(**arguments)
        print(f"DONE   {text}")
        JOURNAL.parent.mkdir(exist_ok=True)
        with JOURNAL.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.now(UTC):%Y-%m-%d %H:%M:%S} UTC  {text}\n")
        return answer


def user(name: str, step: Steps) -> None:
    iam = boto3.client("iam")
    keys = iam.list_access_keys(UserName=name)["AccessKeyMetadata"]
    if not keys:
        print(f"{name} has no access key")
    # Switch off, not delete: a key that is off can be looked at, and it can be switched on again when we were wrong.
    for key in keys:
        if key["Status"] == "Active":
            step(f"switch off the key {key['AccessKeyId']} of {name}, made on {key['CreateDate']:%d %b %Y}", iam.update_access_key, UserName=name, AccessKeyId=key["AccessKeyId"], Status="Inactive")
        else:
            print(f"       the key {key['AccessKeyId']} is off already")
    # Short-lived keys that were made with this key stay valid for hours. A "deny everything" stops them too.
    step(f"forbid {name} everything", iam.put_user_policy, UserName=name, PolicyName=NAME, PolicyDocument=json.dumps(NOTHING))
    print("\nNow look: did they make other users, keys or roles?  python ../aws-audit/aws_audit.py --all-regions")


def role(name: str, step: Steps) -> None:
    iam = boto3.client("iam")
    now = f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}"
    # Forbids everything to keys that were handed out before this second. AWS gives the rightful server new ones, so it goes on working.
    old = {"Version": "2012-10-17", "Statement": [{"Effect": "Deny", "Action": "*", "Resource": "*", "Condition": {"DateLessThan": {"aws:TokenIssueTime": now}}}]}
    step(f"throw out everybody who got keys of the role {name} before {now}", iam.put_role_policy, RoleName=name, PolicyName=NAME, PolicyDocument=json.dumps(old))
    print("\nIf the hole through which they got the keys is still open, they come back in a minute. Close the hole first, or cut the server off.")


def server(name: str, step: Steps, region: str | None) -> None:
    ec2 = boto3.client("ec2", region_name=region)
    box = ec2.describe_instances(InstanceIds=[name])["Reservations"][0]["Instances"][0]
    label = [{"Key": "incident", "Value": f"{datetime.now(UTC):%Y-%m-%d}"}, {"Key": "do-not-delete", "Value": "evidence"}]
    step(f"write \"evidence, do not delete\" on {name}", ec2.create_tags, Resources=[name], Tags=label)
    step("switch on the protection against deleting", ec2.modify_instance_attribute, InstanceId=name, DisableApiTermination={"Value": True})
    for disk in box["BlockDeviceMappings"]:
        volume = disk["Ebs"]["VolumeId"]
        step(f"copy the disk {volume}", ec2.create_snapshot, VolumeId=volume, Description=f"Evidence of {name}", TagSpecifications=[{"ResourceType": "snapshot", "Tags": label}])
    found = ec2.describe_security_groups(Filters=[{"Name": "group-name", "Values": [NAME]}, {"Name": "vpc-id", "Values": [box["VpcId"]]}])["SecurityGroups"]
    if found:
        wall = found[0]["GroupId"]
    else:
        made = step(f"make a firewall without any rule in {box['VpcId']}", ec2.create_security_group, GroupName=NAME, Description="Nothing in, nothing out", VpcId=box["VpcId"])
        wall = made["GroupId"] if made else "sg-new"
        # Every new firewall group lets everything out. This rule has to go.
        step("take away its rule \"everything may go out\"", ec2.revoke_security_group_egress, GroupId=wall, IpPermissions=[{"IpProtocol": "-1", "IpRanges": [{"CidrIp": "0.0.0.0/0"}]}])
    step(f"put {name} behind it", ec2.modify_instance_attribute, InstanceId=name, Groups=[wall])
    print("\nThe server still runs, and its memory is still there for the experts. A connection that is open now can live on for some minutes.")
    if box.get("IamInstanceProfile"):
        print(f"It has a role ({box['IamInstanceProfile']['Arn'].rsplit('/', 1)[-1]}). Its keys may be stolen too:  python contain.py role NAME")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["user", "role", "server"])
    p.add_argument("name")
    p.add_argument("--region", help="only for server")
    p.add_argument("--really", action="store_true", help="without this, nothing happens")
    a = p.parse_args()
    step = Steps(a.really)
    try:
        server(a.name, step, a.region) if a.what == "server" else {"user": user, "role": role}[a.what](a.name, step)
    except ClientError as e:
        sys.exit(f"\nAWS says no: {e.response['Error']['Message']}")
    if not a.really:
        print("\nNothing has happened. If this is right, add --really.")


if __name__ == "__main__":
    main()
