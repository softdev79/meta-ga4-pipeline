import json
import time

import boto3
import pytest
from moto import mock_aws
from sqlalchemy import func, select

from app.consumers import handle_event
from app.events import Relay, SqsBus, emit
from app.models import Event, RestockRequest
from app.worker import drain_once


def wait_for(check, seconds=3):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if result := check():
            return result
        time.sleep(0.02)
    raise AssertionError("it never happened")


def test_an_undone_change_leaves_no_event_behind(app, client):
    with pytest.raises(RuntimeError), app.state.db.begin() as s:
        emit(s, "order.placed", "test", 1)
        s.flush()
        raise RuntimeError("the change failed")
    with app.state.db.read() as s:
        assert s.scalar(select(func.count()).select_from(Event)) == 0


def test_low_stock_opens_one_restock_request(api, item):
    change = 15 - item["available"]
    api("arjun").post("/stock/adjust", {"warehouse": "BLR", "sku": item["sku"], "change": change, "reason": "counted the shelf"})
    [request] = wait_for(lambda: api("arjun").get("/stock/restock-requests").json())
    assert (request["warehouse"], request["sku"], request["quantity"]) == ("BLR", item["sku"], 85)
    api("arjun").post("/stock/adjust", {"warehouse": "BLR", "sku": item["sku"], "change": -1, "reason": "one broken"})
    time.sleep(0.2)
    assert len(api("arjun").get("/stock/restock-requests").json()) == 1


def test_the_same_event_twice_does_the_work_once(app, client, item):
    with app.state.db.begin() as s:
        s.connection().exec_driver_sql(f"UPDATE stock SET on_hand = reserved WHERE warehouse = 'BLR' AND sku = '{item['sku']}'")
    message = {"id": 990001, "type": "order.placed", "data": {"stock": [{"warehouse": "BLR", "sku": item["sku"]}]}}
    assert handle_event(app.state.db, message) == ["watch_stock"]
    assert handle_event(app.state.db, message) == []
    with app.state.db.read() as s:
        assert s.scalar(select(func.count()).select_from(RestockRequest)) == 1


class CrashOnce:
    """A bus that delivers the message and then dies, before the relay can write down that it was delivered."""

    def __init__(self):
        self.delivered, self.crashed = [], False

    def publish(self, messages):
        self.delivered += [m["id"] for m in messages]
        if not self.crashed:
            self.crashed = True
            raise ConnectionError("power cut")


def test_a_crash_after_sending_means_sent_twice_never_lost(app):
    app.state.db.create_tables()
    with app.state.db.begin() as s:
        emit(s, "order.placed", "test", 1)
    bus = CrashOnce()
    relay = Relay(app.state.db, bus, hub=None, seconds=0)
    with pytest.raises(ConnectionError):
        relay.deliver_waiting()
    relay.deliver_waiting()
    assert len(bus.delivered) == 2 and len(set(bus.delivered)) == 1
    assert relay.deliver_waiting() == []


class Bus:
    def publish(self, messages):
        pass


def test_every_copy_of_the_server_tells_its_own_dashboards(app):
    """Two copies share one database. Only one of them delivers an event, but the dashboards of both must hear about it, once."""
    db = app.state.db
    db.create_tables()
    copies = [Relay(db, Bus(), hub=None, seconds=0) for _ in range(2)]
    with db.begin() as s:
        emit(s, "order.placed", "long ago", 1)
    copies[0].deliver_waiting()
    assert [c.news() for c in copies] == [[], []], "a new server does not repeat old news"
    with db.begin() as s:
        wanted = {emit(s, "order.placed", "test", n).order_id for n in (2, 3)}
    assert len(copies[0].deliver_waiting()) == 2 and copies[1].deliver_waiting() == []
    assert [{m["order_id"] for m in c.news()} for c in copies] == [wanted, wanted]
    assert [c.news() for c in copies] == [[], []]


def test_an_event_that_was_saved_late_is_not_forgotten(app):
    db = app.state.db
    db.create_tables()
    copy = Relay(db, Bus(), hub=None, seconds=0)
    copy.news()
    with db.begin() as s:
        s.add(Event(id=501, type="order.placed", data={}, actor="fast"))
    copy.deliver_waiting()
    assert [m["id"] for m in copy.news()] == [501]
    with db.begin() as s:
        s.add(Event(id=500, type="order.placed", data={}, actor="slow"))
    copy.deliver_waiting()
    assert [m["id"] for m in copy.news()] == [500]


@mock_aws
def test_events_travel_through_sqs_to_the_worker(app, item, monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "test")
    sqs = boto3.client("sqs", region_name="us-east-1")
    url = sqs.create_queue(QueueName="events")["QueueUrl"]
    db = app.state.db
    with db.begin() as s:
        s.connection().exec_driver_sql(f"UPDATE stock SET on_hand = reserved WHERE warehouse = 'BLR' AND sku = '{item['sku']}'")
        for _ in range(12):  # more than one SQS batch
            emit(s, "order.placed", "test", 1, stock=[{"warehouse": "BLR", "sku": item["sku"]}])
    app.state.relay.bus = None  # only our own relay below
    assert len(Relay(db, SqsBus(url, sqs), None, 0).deliver_waiting()) == 12
    sqs.send_message(QueueUrl=url, MessageBody="this is not JSON")
    handled = sum(drain_once(db, sqs, url, wait=0) for _ in range(4))
    assert handled >= 13
    with db.read() as s:
        assert s.scalar(select(func.count()).select_from(RestockRequest)) == 1
    left = sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["ApproximateNumberOfMessagesNotVisible"])["Attributes"]
    assert left["ApproximateNumberOfMessagesNotVisible"] == "1", "the unreadable message must stay in the queue"


def test_a_partly_failed_sqs_batch_is_noticed():
    class HalfBroken:
        def send_message_batch(self, **_):
            return {"Successful": [], "Failed": [{"Id": "1", "Code": "ServiceUnavailable"}]}
    with pytest.raises(RuntimeError, match="refused 1"):
        SqsBus("https://sqs.us-east-1.amazonaws.com/1/q", HalfBroken()).publish([{"id": 1}])


def test_messages_are_plain_json(app, client, api, new_order):
    new_order()
    [event] = [e for e in api("priya").get("/ops/events").json() if e["type"] == "order.placed"]
    json.dumps(event)
    assert "customer" not in json.dumps(event), "events travel far; keep personal data out of them"
