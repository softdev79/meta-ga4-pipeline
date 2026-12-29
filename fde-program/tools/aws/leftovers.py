"""What am I still paying for?  Run this at the end of every AWS lab.

    python leftovers.py                      look in us-east-1
    python leftovers.py --region ap-south-1  look somewhere else (repeat the flag for several)
    python leftovers.py --all-regions        look everywhere (slower, do it once a month)

It only reads. It prints the exact command to remove each thing, and you decide.
Prices are approximate us-east-1 list prices, checked in December 2026.
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor

import boto3
from botocore.exceptions import BotoCoreError, ClientError

HOURS = 730  # average hours in a month
EC2_HOURLY = {"t3.micro": 0.0104, "t3.small": 0.0208, "t4g.micro": 0.0084, "t4g.small": 0.0168,
              "c7i-flex.large": 0.0848, "m7i-flex.large": 0.0958}
RDS_HOURLY = {"db.t3.micro": 0.018, "db.t4g.micro": 0.016}


def ec2_instances(s):
    for page in s.client("ec2").get_paginator("describe_instances").paginate():
        for i in (i for r in page["Reservations"] for i in r["Instances"]):
            state = i["State"]["Name"]
            if state in ("terminated", "shutting-down"):
                continue
            hourly = EC2_HOURLY.get(i["InstanceType"], 0.10) + 0.005 if state == "running" else 0  # +0.005: public IPv4
            yield (f"EC2 {i['InstanceType']} ({state})", i["InstanceId"], hourly * HOURS,
                   f"aws ec2 terminate-instances --instance-ids {i['InstanceId']}")


def ebs_volumes(s):
    for page in s.client("ec2").get_paginator("describe_volumes").paginate():
        for v in page["Volumes"]:
            attached = "attached" if v["Attachments"] else "NOT attached"
            yield (f"EBS disk {v['Size']} GiB ({attached})", v["VolumeId"], v["Size"] * 0.08,
                   f"aws ec2 delete-volume --volume-id {v['VolumeId']}")


def elastic_ips(s):
    for a in s.client("ec2").describe_addresses()["Addresses"]:
        yield ("Elastic IP address", a.get("PublicIp", "?"), 0.005 * HOURS,
               f"aws ec2 release-address --allocation-id {a.get('AllocationId')}")


def nat_gateways(s):
    for n in s.client("ec2").describe_nat_gateways()["NatGateways"]:
        if n["State"] not in ("deleted", "deleting"):
            yield ("NAT gateway", n["NatGatewayId"], 0.045 * HOURS,
                   f"aws ec2 delete-nat-gateway --nat-gateway-id {n['NatGatewayId']}")


def interface_endpoints(s):
    for e in s.client("ec2").describe_vpc_endpoints()["VpcEndpoints"]:
        if e["VpcEndpointType"] == "Interface":
            yield (f"VPC interface endpoint {e['ServiceName'].split('.')[-1]}", e["VpcEndpointId"],
                   0.01 * HOURS * max(1, len(e.get("SubnetIds", []))),
                   f"aws ec2 delete-vpc-endpoints --vpc-endpoint-ids {e['VpcEndpointId']}")


def load_balancers(s):
    for lb in s.client("elbv2").describe_load_balancers()["LoadBalancers"]:
        yield (f"Load balancer ({lb['Type']})", lb["LoadBalancerName"], 0.0225 * HOURS,
               f"aws elbv2 delete-load-balancer --load-balancer-arn {lb['LoadBalancerArn']}")


def databases(s):
    for d in s.client("rds").describe_db_instances()["DBInstances"]:
        cost = RDS_HOURLY.get(d["DBInstanceClass"], 0.10) * HOURS + d["AllocatedStorage"] * 0.115
        yield (f"RDS {d['Engine']} {d['DBInstanceClass']}", d["DBInstanceIdentifier"], cost,
               f"aws rds delete-db-instance --db-instance-identifier {d['DBInstanceIdentifier']} --skip-final-snapshot")


def caches(s):
    for c in s.client("elasticache").describe_cache_clusters()["CacheClusters"]:
        yield (f"ElastiCache {c.get('CacheNodeType')}", c["CacheClusterId"], 0.0128 * HOURS * c.get("NumCacheNodes", 1),
               f"aws elasticache delete-cache-cluster --cache-cluster-id {c['CacheClusterId']}")


def clusters(s):
    for name in s.client("eks").list_clusters()["clusters"]:
        yield ("EKS control plane", name, 0.10 * HOURS, "terraform destroy (Module 11, eks-sprint) - nodes first")


def secrets(s):
    for x in s.client("secretsmanager").list_secrets()["SecretList"]:
        yield ("Secrets Manager secret", x["Name"], 0.40,
               f"aws secretsmanager delete-secret --secret-id {x['Name']} --recovery-window-in-days 7")


def parameters(s):
    mine = [{"Key": "Name", "Option": "BeginsWith", "Values": ["/meridian/"]}]
    names = [p["Name"] for p in s.client("ssm").describe_parameters(ParameterFilters=mine, MaxResults=50)["Parameters"]]
    if names:  # free, but a secret that nobody needs any more should not lie around
        yield ("Lab secrets in Parameter Store", f"{len(names)} under /meridian/", 0.0, f"aws ssm delete-parameters --names {' '.join(sorted(names))}")


def stacks(s):
    for page in s.client("cloudformation").get_paginator("describe_stacks").paginate():
        for x in page["Stacks"]:
            if {"Key": "Project", "Value": "fde-program"} in x.get("Tags", []):
                yield ("Lab stack still up", x["StackName"], 0.0, f"tools/aws/stack.sh down {x['StackName']}")


CHECKS = [ec2_instances, ebs_volumes, elastic_ips, nat_gateways, interface_endpoints, load_balancers, databases,
          caches, clusters, secrets, parameters, stacks]


def scan(region: str) -> tuple[list[tuple], list[str]]:
    found, skipped = [], []
    sessions = [boto3.Session(region_name=region) for _ in CHECKS]  # one each: boto3 sessions must not be shared by threads

    def one(check, session):
        try:
            return [(region, *row) for row in check(session)], None
        except (ClientError, BotoCoreError) as err:
            code = err.response["Error"]["Code"] if isinstance(err, ClientError) else type(err).__name__
            return [], f"{region}: could not check {check.__name__.replace('_', ' ')} ({code})"

    with ThreadPoolExecutor(max_workers=6) as pool:
        for rows, problem in pool.map(one, CHECKS, sessions):
            found += rows
            skipped += [problem] if problem else []
    return found, skipped


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--region", action="append")
    parser.add_argument("--all-regions", action="store_true")
    args = parser.parse_args(argv)
    regions = args.region or ["us-east-1"]
    if args.all_regions:
        regions = [r["RegionName"] for r in boto3.client("ec2", region_name="us-east-1").describe_regions()["Regions"]]

    found, skipped = [], []
    for region in regions:
        rows, problems = scan(region)
        found, skipped = found + rows, skipped + problems

    if not found:
        print(f"Nothing found in {', '.join(regions)}. You are not paying for any of the usual suspects.")
    else:
        for region, what, name, monthly, _ in sorted(found, key=lambda r: -r[3]):
            print(f"  {region:<14} {what:<40} {name:<30} about ${monthly:6.2f} a month if left on")
        print(f"\n  Total if you change nothing: about ${sum(r[3] for r in found):.2f} a month\n\nTo remove them:")
        for region, _, _, _, command in sorted(found, key=lambda r: -r[3]):
            print(f"  {command}" + (f" --region {region}" if command.startswith("aws ") else ""))
    for problem in skipped:
        print(f"  note: {problem}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
