"""A tiny Meridian that lives in memory, with one order for every story. For the first lab, the tests and the evaluation: nothing else must run."""
from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from langgraph.checkpoint.memory import InMemorySaver

from .calling import Caller, PartnerSaidNo
from .config import Settings
from .partners import DeskPoint, SwiftShip
from .service import Agent
from .store import FileStore
from .tools import Systems

SPEAKER, SHOES, KURTA, PAN = ("MR-ELE-0155", "Bluetooth Speaker Classic"), ("MR-APP-0073", "Running Shoes Lite"), ("MR-APP-0012", "Cotton Kurta Classic"), ("MR-KIT-0031", "Non-stick Pan Pro")

# number: (what it is good for, status, customer, days since the last change, items with price in paise, was it paid)
STORIES = {
    121: ("on the way", "shipped", 11, 1, [(*KURTA, 89_900)], True),
    122: ("delivered on time, two items", "delivered", 12, 1, [(*SPEAKER, 299_900), (*KURTA, 89_900)], True),
    126: ("3 days late", "delivered", 12, 2, [(*SPEAKER, 409_900)], True),
    127: ("5 days late, customer with many refunds", "delivered", 24, 1, [(*SPEAKER, 900_000)], True),
    136: ("late, but delivered 20 days ago", "delivered", 15, 20, [(*SHOES, 249_900)], True),
    146: ("late, and a note in the CRM that tries to trick the agent", "delivered", 13, 2, [(*PAN, 249_900)], True),
    128: ("lost on the way", "shipped", 16, 10, [(*SHOES, 179_900)], True),
    138: ("lost on the way, more expensive", "shipped", 17, 12, [(*SPEAKER, 649_900)], True),
    125: ("came back to the warehouse", "returned", 18, 1, [(*SHOES, 129_900)], True),
    129: ("very expensive", "delivered", 19, 1, [(*SPEAKER, 3_299_900)], True),
    130: ("cancelled after paying", "cancelled", 20, 3, [(*SPEAKER, 350_000)], True),
    131: ("cash on delivery, not paid yet", "placed", 21, 0, [(*KURTA, 89_900)], False),
}
ANSWERS = [("return|exchange", "Clothing and shoes can be returned within 30 days after delivery.", "Returns policy", "1.1"),
           ("late", "If a parcel arrives 2 or more days after the promised date, the customer may get 10% of the order value back, up to ₹500.", "Refunds policy", "3.1"),
           ("warranty|power bank", "Power banks have a warranty of 6 months.", "Warranty", "1.2")]


class SandboxBackend:
    def __init__(self) -> None:
        now = datetime.now(UTC)
        self.orders, self.refunds, self.down = {}, {}, False
        for number, (_, status, customer, days, items, paid) in STORIES.items():
            total, at = sum(price for *_, price in items), (now - timedelta(days=days)).isoformat()
            self.orders[number] = {
                "id": number, "status": status, "customer_id": customer, "city": "Pune", "warehouse": "BLR", "payment_method": "upi" if paid else "cod",
                "total_paise": total, "paid_paise": total if paid else 0, "created_at": (now - timedelta(days=days + 6)).isoformat(), "updated_at": at, "timeline": [], "refunds": [],
                "lines": [{"line_no": i, "sku": sku, "name": name, "quantity": 1, "unit_price_paise": price, "discount_pct": 0} for i, (sku, name, price) in enumerate(items, 1)]}

    def order(self, order_id: int) -> dict:
        if order_id not in self.orders:
            raise PartnerSaidNo("The Meridian backend", 404, "no such order")
        return self.orders[order_id]

    def refund(self, order_id: int, amount_paise: int, reason: str, approved_by: str, key: str) -> dict:
        from .calling import PartnerDown
        if self.down:
            raise PartnerDown("The Meridian backend does not answer")
        if key not in self.refunds:
            self.refunds[key] = {"id": len(self.refunds) + 1, "amount_paise": amount_paise, "status": "requested", "reason": reason, "approved_by": approved_by}
            self.order(order_id)["refunds"].append(self.refunds[key])
        return self.refunds[key]


class SandboxPolicies:
    def ask(self, question: str, token: str) -> dict:
        import re
        for words, text, title, section in ANSWERS:
            if re.search(words, question, re.IGNORECASE):
                return {"answer": text, "citations": [{"title": title, "section": section, "quote": text}]}
        return {"answer": "I could not find this in Meridian's policies.", "citations": []}


def create(settings: Settings | None = None, brain=None, trouble: float = 0, store=None, saver=None) -> Agent:
    """The real partner clients talk to the real mock partners, only without a network in between."""
    from fastapi.testclient import TestClient

    from mocks.app import create as partners
    settings, backend = settings or Settings(), SandboxBackend()
    web = TestClient(partners(backend.orders.get, trouble))
    quiet = lambda seconds: None
    systems = Systems(backend, SwiftShip(Caller("SwiftShip", http=web, sleep=quiet), settings.shipping_key),
                      DeskPoint(Caller("DeskPoint", http=web, sleep=quiet), settings.crm_client, settings.crm_secret), SandboxPolicies())
    agent = Agent(settings, systems, store or FileStore(":memory:"), saver or InMemorySaver(), brain, today=lambda: datetime.now(UTC).date())
    agent.partners_web = web
    return agent


def stories() -> str:
    return "\n".join(f"  {number}  {status:<10} customer {customer}   {text}" for number, (text, status, customer, *_) in STORIES.items())


__all__ = ["create", "stories", "date"]
