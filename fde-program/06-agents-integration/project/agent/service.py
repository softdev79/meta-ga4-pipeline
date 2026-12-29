"""Puts the parts together: brain, tools, conversation, refund workflow."""
from __future__ import annotations

import sqlite3
import uuid
from datetime import date

from . import chat
from .auth import Person
from .brains import brain_for
from .calling import Caller
from .config import Settings
from .partners import Backend, DeskPoint, Policies, SwiftShip
from .refund_rules import money
from .refunds import NotAllowed, Refunds
from .store import DynamoStore, FileStore
from .tools import Desk, Systems


def connect(s: Settings) -> Systems:
    """Every partner gets its own Caller, so a broken courier cannot slow down the CRM."""
    return Systems(Backend(Caller("The Meridian backend", s.backend_url), s.password), SwiftShip(Caller("SwiftShip", s.partners_url), s.shipping_key),
                   DeskPoint(Caller("DeskPoint", s.partners_url), s.crm_client, s.crm_secret), Policies(Caller("The policy copilot", s.copilot_url)))


class Agent:
    def __init__(self, settings: Settings, systems: Systems, store, saver, brain=None, notify=lambda request: None, today=date.today) -> None:
        self.settings, self.systems, self.store, self.today = settings, systems, store, today
        self.brain = brain or brain_for(settings)
        self.refunds = Refunds(systems.backend, systems.crm, store, saver, notify, settings.expire_hours)
        self.graph = chat.build(self.brain, saver, settings.max_steps, store.log)

    def desk(self, person: Person, thread_id: str = "") -> Desk:
        return Desk(person, self.systems, self.refunds, self.store.log, thread_id, self.today)

    def chat(self, person: Person, message: str, thread_id: str | None = None) -> dict:
        if thread_id and not thread_id.startswith(f"{person.name}."):  # the number in a link must not open somebody else's conversation
            raise NotAllowed(404, "There is no such conversation.")
        thread_id = thread_id or f"{person.name}.{uuid.uuid4().hex[:12]}"
        state = self.graph.invoke({"messages": [{"role": "user", "text": message}], "steps": 0}, {"configurable": {"thread_id": thread_id}},
                                  context=chat.Context(self.desk(person, thread_id)))
        start = max(i for i, m in enumerate(state["messages"]) if m["role"] == "user")
        results = [r for m in state["messages"][start:] if m["role"] == "tool" for r in m["results"]]
        asked = next((r["output"] for r in results if r["output"].get("approval_id")), None)
        return {"thread_id": thread_id, "reply": state["messages"][-1]["text"],
                "citations": [c for r in results if r["name"] == "search_policy" for c in r["output"].get("citations", [])],
                "steps": [{"tool": r["name"], "summary": r["summary"]} for r in results],
                "pending_approval": {"id": asked["approval_id"], "amount": asked["amount"]} if asked else None}

    @classmethod
    def create(cls, s: Settings) -> Agent:
        if s.table:  # on AWS
            from langgraph_checkpoint_aws import DynamoDBSaver
            saver = DynamoDBSaver(s.threads_table, region_name=s.region, ttl_seconds=30 * 24 * 3600, consistent_read=True)
            return cls(s, connect(s), DynamoStore(s.table, s.region), saver, notify=sns(s))
        from langgraph.checkpoint.sqlite import SqliteSaver
        store = FileStore(s.data_file)
        return cls(s, connect(s), store, SqliteSaver(sqlite3.connect(s.data_file.with_name("threads.db"), check_same_thread=False)))


def sns(s: Settings):
    import boto3
    client = boto3.client("sns", region_name=s.region)

    def notify(request: dict) -> None:
        """No customer data in the message: e-mail is not a safe place for it."""
        if s.topic:
            client.publish(TopicArn=s.topic, Subject="A refund waits for your decision",
                           Message=f"{money(request['amount_paise'])} for order {request['order_id']}. {request['reason']} "
                                   f"Needs: {request['approver']}. Please open the Approvals page of the dashboard.")
    return notify
