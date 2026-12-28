"""The other side of the queue: takes events from SQS and runs the consumers.   python -m app.worker"""
from __future__ import annotations

import json
import logging
import signal

from . import observability
from .config import Settings
from .consumers import handle_event
from .db import Database

log = logging.getLogger("meridian")


def drain_once(db: Database, sqs, queue_url: str, wait: int = 20) -> int:
    """Take up to ten messages. Delete each one only after its work is saved."""
    messages = sqs.receive_message(QueueUrl=queue_url, MaxNumberOfMessages=10, WaitTimeSeconds=wait).get("Messages", [])
    for message in messages:
        try:
            event = json.loads(message["Body"])
            observability.request_id.set(event.get("request_id"))
            ran = handle_event(db, event)
            log.info("event handled", extra={"event_id": event["id"], "type": event["type"], "ran": ran})
        except Exception:  # do NOT delete it: SQS shows it again later, and after 5 tries moves it to the dead-letter queue
            log.exception("event failed", extra={"message_id": message["MessageId"]})
            continue
        sqs.delete_message(QueueUrl=queue_url, ReceiptHandle=message["ReceiptHandle"])
    return len(messages)


def main() -> None:
    import boto3
    settings = Settings()
    if not settings.event_queue_url:
        raise SystemExit("Set MERIDIAN_EVENT_QUEUE_URL first. Without a queue the API runs the consumers itself.")
    observability.setup_logging(settings.log_level)
    db = Database(settings.database_url)
    db.create_tables()
    sqs = boto3.client("sqs", region_name=settings.event_queue_url.split(".")[1])
    running = True

    def stop(*_):  # finish the message in hand, then leave: nothing is lost during a deployment
        nonlocal running
        running = False
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    log.info("worker started")
    while running:
        drain_once(db, sqs, settings.event_queue_url)


if __name__ == "__main__":
    main()
