"""The refund workflow. It may wait for a person for hours, and the computer may restart in between: every step is saved.

    START -> wait_for_person -+-> check_again -+-> pay -> tell_crm -> END
                              |                +-> END          (the order changed while we waited)
                              +-> tell_crm -> END               (the person said no)
"""
from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, RetryPolicy, interrupt

from .auth import Person
from .calling import PartnerDown, PartnerSaidNo
from .refund_rules import RANK, Decision, money


class NotAllowed(Exception):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(detail)
        self.status, self.detail = status, detail


class Case(TypedDict, total=False):
    id: str
    order_id: int
    customer_id: int
    amount_paise: int
    kind: str
    policy: str
    answer: dict  # {"decision": "approve" | "reject", "by": "sofia"}
    stopped: str


class Refunds:
    def __init__(self, backend, crm, store, checkpointer, notify=lambda request: None, expire_hours: int = 48,
                 now=lambda: datetime.now(UTC)) -> None:
        self.backend, self.crm, self.store, self.notify, self.now = backend, crm, store, notify, now
        self.expire_after = timedelta(hours=expire_hours)
        graph = StateGraph(Case)
        graph.add_node("wait_for_person", self._wait_for_person)
        graph.add_node("check_again", self._check_again)
        graph.add_node("pay", self._pay, retry_policy=RetryPolicy(max_attempts=2, retry_on=PartnerDown))
        graph.add_node("tell_crm", self._tell_crm)
        graph.add_edge(START, "wait_for_person")
        graph.add_conditional_edges("wait_for_person", lambda c: "check_again" if c["answer"]["decision"] == "approve" else "tell_crm",
                                    ["check_again", "tell_crm"])
        graph.add_conditional_edges("check_again", lambda c: END if c.get("stopped") else "pay", ["pay", END])
        graph.add_edge("pay", "tell_crm")
        graph.add_edge("tell_crm", END)
        self.graph = graph.compile(checkpointer=checkpointer)

    # ---- the steps ---------------------------------------------------------------------------------------------------

    def _wait_for_person(self, case: Case) -> dict:
        answer = interrupt({"question": f"Refund {money(case['amount_paise'])} on order {case['order_id']}?"})  # the program stops here
        return {"answer": answer}                                                                                # and goes on here

    def _check_again(self, case: Case) -> dict:
        """The world may have changed while we waited: somebody could have refunded this order by hand."""
        order = self.backend.order(case["order_id"])
        left = order["paid_paise"] - sum(r["amount_paise"] for r in order["refunds"] if r["status"] != "failed")
        if left >= case["amount_paise"]:
            return {}
        reason = f"Only {money(left)} can still be refunded on this order."
        self.store.change(case["id"], "approved", "stopped", result=reason)
        return {"stopped": reason}

    def _pay(self, case: Case) -> dict:
        """The key makes this safe to repeat: the backend gives the same refund back instead of paying twice."""
        refund = self.backend.refund(case["order_id"], case["amount_paise"], f"{case['kind'].replace('_', ' ')} ({case['policy']})",
                                     approved_by=case["answer"]["by"], key=f"approval-{case['id']}")
        self.store.change(case["id"], "approved", "paid", result=f"Refund {refund['id']} was started.")
        self.store.log("paid", who=case["answer"]["by"], order_id=case["order_id"], what=case["id"], summary=f"{money(case['amount_paise'])}, refund {refund['id']}")
        return {}

    def _tell_crm(self, case: Case) -> dict:
        said_yes = case["answer"]["decision"] == "approve"
        note = f"Refund of {money(case['amount_paise'])} for order {case['order_id']} was {'approved' if said_yes else 'rejected'} by {case['answer']['by']}."
        try:
            self.crm.add_note(case["customer_id"], note, key=case["id"])
        except (PartnerDown, PartnerSaidNo) as err:  # a missing note must not stop a refund that was already paid
            self.store.log("problem", who="agent", order_id=case["order_id"], what="crm note", summary=str(err))
        return {}

    # ---- used by the agent and by the API ----------------------------------------------------------------------------

    def start(self, kind: str, order: dict, decision: Decision, asked_by: str, thread_id: str) -> dict:
        request = {"id": uuid.uuid4().hex[:12], "order_id": order["id"], "customer_id": order["customer_id"], "kind": kind,
                   "amount_paise": decision.amount_paise, "policy": decision.policy, "reason": f"{kind.replace('_', ' ').capitalize()}. {decision.because}",
                   "evidence": list(decision.evidence), "approver": decision.approver, "asked_by": asked_by, "thread_id": thread_id,
                   "requested_at": self.now().isoformat(timespec="seconds"), "status": "waiting"}
        open_one = self.store.open(request)
        if open_one["id"] != request["id"]:
            return open_one | {"already_asked": True}
        self.graph.invoke({k: request[k] for k in ("id", "order_id", "customer_id", "amount_paise", "kind", "policy")}, self._thread(request["id"]))
        self.store.log("asked", who=asked_by, order_id=order["id"], thread_id=thread_id, what=request["id"],
                       summary=f"{money(decision.amount_paise)}, {decision.policy}, needs {decision.approver}")
        self.notify(request)
        return request | {"already_asked": False}

    def waiting(self) -> list[dict]:
        requests = self.store.with_status("waiting")
        for r in requests:
            if self._too_old(r):
                self.store.change(r["id"], "waiting", "expired", result="Nobody decided in time.")
        return sorted((r for r in requests if not self._too_old(r)), key=lambda r: r["requested_at"])

    def decide(self, person: Person, request_id: str, decision: str) -> dict:
        request = self.store.get(request_id)
        if request is None:
            raise NotAllowed(404, "There is no such request.")
        if RANK.get(person.role, 0) < RANK[request["approver"]]:
            raise NotAllowed(403, f"This amount needs the role {request['approver']}." if person.role in RANK else "Only support or a manager can decide this.")
        if self._too_old(request):
            raise NotAllowed(409, "This request is too old. Please ask again.")
        status = "approved" if decision == "approve" else "rejected"
        if not self.store.change(request_id, "waiting", status, decided_by=person.name, decided_at=self.now().isoformat(timespec="seconds")):
            raise NotAllowed(409, f"Somebody was faster: this request is already {self.store.get(request_id)['status']}.")
        self.store.log(status, who=person.name, order_id=request["order_id"], what=request_id, summary=money(request["amount_paise"]))
        return self.go_on(request_id)

    def go_on(self, request_id: str) -> dict:
        """Continue a decided request. Safe to call again and again: finished steps are not repeated."""
        request, thread = self.store.get(request_id), self._thread(request_id)
        state = self.graph.get_state(thread)
        answer = {"decision": "approve" if request["status"] != "rejected" else "reject", "by": request["decided_by"]}
        try:
            if state.interrupts:
                self.graph.invoke(Command(resume=answer), thread)
            elif state.next:  # it was interrupted by a crash or a partner that was down, not by us
                self.graph.invoke(None, thread)
        except PartnerDown as down:
            self.store.log("problem", who="agent", order_id=request["order_id"], what=request_id, summary=f"{down}. Will try again.")
        return self.store.get(request_id)

    def go_on_with_all(self) -> int:
        """A clock calls this every few minutes. It finishes refunds that were approved but not paid yet."""
        stuck = self.store.with_status("approved")
        for request in stuck:
            self.go_on(request["id"])
        return len(stuck)

    @staticmethod
    def _thread(request_id: str) -> dict:
        return {"configurable": {"thread_id": f"refund-{request_id}"}}

    def _too_old(self, request: dict) -> bool:
        return request["status"] == "waiting" and self.now() - datetime.fromisoformat(request["requested_at"]) > self.expire_after
