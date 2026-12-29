"""Send a wave of orders into the queue on AWS and watch how the workers eat it.

    python burst.py send --orders 1000 --seconds 20    the wave. Add --twice to send every order two times
    python burst.py watch                              the length of the queue every 5 seconds, until it is empty
    python burst.py check                              is every order saved, and none twice?
    python burst.py poison                             send one broken order
    python burst.py failed                             orders that failed three times
    python burst.py again                              put them back into the queue (after you repaired the cause)

Needs the stack from aws/burst.yaml. Another stack name: --stack NAME
"""
from __future__ import annotations

import argparse
import json
import random
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import boto3

TICKETS = Path(__file__).parent / "build" / "tickets.json"


def outputs(stack: str) -> dict:
    found = boto3.client("cloudformation").describe_stacks(StackName=stack)["Stacks"][0]["Outputs"]
    return {o["OutputKey"]: o["OutputValue"] for o in found}


def send(where: dict, count: int, seconds: float, twice: bool = False, rng=random.Random(1)) -> list[str]:
    """SQS takes up to 10 messages in one call. That is 10 times faster, and only a tenth of the price."""
    sqs, tickets = boto3.client("sqs"), [uuid.uuid4().hex for _ in range(count)]
    messages = [json.dumps({"ticket": t, "total_paise": rng.randint(10_000, 900_000)}) for t in tickets] * (2 if twice else 1)
    batches = [messages[i:i + 10] for i in range(0, len(messages), 10)]

    def one(batch: list[str]) -> None:
        answer = sqs.send_message_batch(QueueUrl=where["Inbox"], Entries=[{"Id": str(i), "MessageBody": m} for i, m in enumerate(batch)])
        if answer.get("Failed"):  # part of a batch can fail, although the call itself worked
            raise RuntimeError(answer["Failed"])

    start = time.monotonic()
    with ThreadPoolExecutor(8) as pool:
        jobs = []
        for n, batch in enumerate(batches):
            time.sleep(max(0, start + seconds * n / len(batches) - time.monotonic()))
            jobs.append(pool.submit(one, batch))
        for job in jobs:
            job.result()
    TICKETS.parent.mkdir(exist_ok=True)
    TICKETS.write_text(json.dumps((json.loads(TICKETS.read_text()) if TICKETS.exists() else []) + tickets))
    print(f"Sent {len(messages):,} messages in {time.monotonic() - start:.0f} seconds.")
    return tickets


def depth(where: dict, queue: str = "Inbox") -> tuple[int, int]:
    names = ["ApproximateNumberOfMessages", "ApproximateNumberOfMessagesNotVisible"]
    a = boto3.client("sqs").get_queue_attributes(QueueUrl=where[queue], AttributeNames=names)["Attributes"]
    return int(a[names[0]]), int(a[names[1]])


def saved(where: dict) -> set[str]:
    pages = boto3.client("dynamodb").get_paginator("scan").paginate(TableName=where["Table"], ProjectionExpression="ticket")
    return {item["ticket"]["S"] for page in pages for item in page["Items"]}


def watch(where: dict, pause: float = 5) -> None:
    start, highest, quiet = time.monotonic(), 1, 0
    while quiet < 2:  # the numbers are approximate, so look twice
        waiting, working = depth(where)
        highest = max(highest, waiting)
        print(f"{time.monotonic() - start:4.0f} s  {'#' * round(40 * waiting / highest):<40} {waiting:,} waiting, {working} in work", flush=True)
        quiet = quiet + 1 if waiting + working == 0 else 0
        time.sleep(pause)
    print("The queue is empty.")


def check(where: dict) -> bool:
    sent, there = json.loads(TICKETS.read_text()), saved(where)
    missing = set(sent) - there
    print(f"{'PASS' if not missing else 'FAIL'}  {len(sent) - len(missing):,} of {len(sent):,} orders are saved")
    print(f"PASS  no order exists twice, because the ticket is the key of the table ({len(there):,} rows)")
    if missing:
        print("      Is the queue empty already? Look with: watch, failed")
    return not missing


def failed(where: dict) -> list[str]:
    """Look without taking anything away: VisibilityTimeout=0 makes the messages visible again at once."""
    answer = boto3.client("sqs").receive_message(QueueUrl=where["Failed"], MaxNumberOfMessages=10, VisibilityTimeout=0, WaitTimeSeconds=2)
    bodies = [m["Body"] for m in answer.get("Messages", [])]
    print("\n".join(bodies) or "Nothing failed.")
    return bodies


def again(where: dict) -> None:
    sqs = boto3.client("sqs")
    arn = sqs.get_queue_attributes(QueueUrl=where["Failed"], AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
    sqs.start_message_move_task(SourceArn=arn)  # without a destination they go back to the queue they came from
    print("The failed orders are on their way back into the inbox.")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="burst", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["send", "watch", "check", "poison", "failed", "again"])
    p.add_argument("--stack", default="meridian-burst")
    p.add_argument("--orders", type=int, default=1000)
    p.add_argument("--seconds", type=float, default=20)
    p.add_argument("--twice", action="store_true")
    a = p.parse_args(argv)
    where = outputs(a.stack)
    if a.command == "send":
        send(where, a.orders, a.seconds, a.twice)
    elif a.command == "poison":
        boto3.client("sqs").send_message(QueueUrl=where["Inbox"], MessageBody=json.dumps({"ticket": "broken-" + uuid.uuid4().hex[:6], "total_paise": -5}))
        print("Sent one order with a negative total. After three tries (about 6 minutes) it is in the failed queue.")
    else:
        {"watch": watch, "check": check, "failed": failed, "again": again}[a.command](where)


if __name__ == "__main__":
    main()
