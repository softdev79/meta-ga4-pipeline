"""Is my AWS account ready for the labs?  Run this before your first AWS lab, and whenever something feels wrong.

    python doctor.py                 check credentials, plan, credits, budget and network
    python doctor.py --bedrock       also list the AI models you can use in Modules 5, 6 and 8

It only reads. It never creates, changes or deletes anything.
"""
from __future__ import annotations

import argparse
import sys

import boto3
from botocore.exceptions import BotoCoreError, ClientError

OK, WARN, BAD = "ok  ", "warn", "FIX "


def attempt(fn, *args, **kwargs):
    """Return (result, None) or (None, short reason). One missing permission must not stop the other checks."""
    try:
        return fn(*args, **kwargs), None
    except ClientError as err:
        return None, err.response["Error"]["Code"]
    except BotoCoreError as err:
        return None, str(err)


def check_identity(session) -> list[tuple[str, str]]:
    who, problem = attempt(session.client("sts").get_caller_identity)
    if problem:
        return [(BAD, f"No working AWS credentials ({problem}). On your own computer run: aws login   In CloudShell you are signed in already")]
    lines = [(OK, f"Signed in to account ending {who['Account'][-4:]} as {who['Arn'].split(':', 5)[-1]}")]
    if who["Arn"].endswith(":root"):
        lines.append((BAD, "You are using the root user. Create an admin user first (Start Here, lesson 3)."))
    return lines


def check_plan(session) -> list[tuple[str, str]]:
    # The Free Tier API lives in us-east-1 whatever region you work in.
    state, problem = attempt(session.client("freetier", region_name="us-east-1").get_account_plan_state)
    if problem:
        return [(WARN, f"Could not read your plan ({problem}). Accounts opened before 15 July 2025 have no plan record.")]
    credits = state.get("accountPlanRemainingCredits", {})
    line = f"{state['accountPlanType'].title()} plan, {state['accountPlanStatus'].lower()}"
    if credits:
        line += f", {credits['amount']:.2f} {credits['unit']} of credits left"
    if state.get("accountPlanExpirationDate"):
        line += f", ends {state['accountPlanExpirationDate']:%d %b %Y}"
    low = credits and credits["amount"] < 20
    return [(WARN if low or state["accountPlanStatus"] == "EXPIRED" else OK, line)]


def check_budget(session) -> list[tuple[str, str]]:
    who, problem = attempt(session.client("sts").get_caller_identity)
    if problem:
        return []
    found, problem = attempt(session.client("budgets", region_name="us-east-1").describe_budgets, AccountId=who["Account"])
    if problem:
        return [(WARN, f"Could not read budgets ({problem})")]
    if not found.get("Budgets"):
        return [(BAD, "No budget alarm. Create one now: Start Here, lesson 3. It is your seat belt.")]
    return [(OK, f"{len(found['Budgets'])} budget(s) watching your spending")]


def check_network(session) -> list[tuple[str, str]]:
    vpcs, problem = attempt(session.client("ec2").describe_vpcs, Filters=[{"Name": "is-default", "Values": ["true"]}])
    if problem:
        return [(WARN, f"Could not read VPCs ({problem})")]
    if not vpcs["Vpcs"]:
        return [(WARN, "No default VPC in this region. Fix: aws ec2 create-default-vpc")]
    return [(OK, "Default network found")]


def bedrock_models(session) -> list[dict]:
    """Models that work on the Free plan: active, on-demand, inside this one region."""
    found, problem = attempt(session.client("bedrock").list_foundation_models, byInferenceType="ON_DEMAND")
    if problem:
        raise SystemExit(f"Could not list Bedrock models ({problem}).")
    return [m for m in found["modelSummaries"] if m.get("modelLifecycle", {}).get("status") == "ACTIVE"]


def show_bedrock(session) -> None:
    models = bedrock_models(session)
    text = [m for m in models if "TEXT" in m["outputModalities"]]
    embed = [m for m in models if "EMBEDDING" in m["outputModalities"]]
    # Small Amazon models first: they are the cheapest and need no extra sign-up form.
    text.sort(key=lambda m: (m["providerName"] != "Amazon", "micro" not in m["modelId"], "lite" not in m["modelId"],
                             m["modelId"]))
    print("\nChat models you can call directly from this region (cheapest Amazon ones first):")
    for m in text[:8]:
        print(f"   {m['modelId']:<48} {m['providerName']} {m['modelName']}")
    print("Embedding models:")
    for m in embed[:5]:
        print(f"   {m['modelId']:<48} {m['providerName']} {m['modelName']}")
    if text and embed:
        print(f"\nPut these in your environment for Modules 5, 6 and 8:\n"
              f"   export BEDROCK_MODEL_ID={text[0]['modelId']}\n   export BEDROCK_EMBED_MODEL_ID={embed[0]['modelId']}")
    else:
        print("\nNothing usable here. Try AWS_REGION=us-east-1. Every AI lab also runs offline, so you are not blocked.")


def main(argv=None, session=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bedrock", action="store_true", help="list usable AI models")
    parser.add_argument("--region", help="default: your configured region, else us-east-1")
    args = parser.parse_args(argv)
    session = session or boto3.Session(region_name=args.region or boto3.Session().region_name or "us-east-1")

    print(f"Region: {session.region_name}")
    results = check_identity(session)
    if results[0][0] != BAD:
        results += check_plan(session) + check_budget(session) + check_network(session)
    for level, message in results:
        print(f"[{level}] {message}")
    if args.bedrock and results[0][0] != BAD:
        show_bedrock(session)
    return 1 if any(level == BAD for level, _ in results) else 0


if __name__ == "__main__":
    sys.exit(main())
