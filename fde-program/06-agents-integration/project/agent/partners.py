"""The four systems the agent talks to. Each class turns the other side's format into ours, so the rest of the code never sees it."""
from __future__ import annotations

import time
from datetime import date, datetime

from .calling import Caller, PartnerSaidNo


class Backend:
    """Module 3. The agent has its own login ("copilot") with few rights: it may read orders, and it may refund only with
    the name of a person who approved."""

    def __init__(self, caller: Caller, password: str) -> None:
        self.caller, self.password, self.token = caller, password, ""

    def _headers(self, fresh: bool = False) -> dict:
        if fresh or not self.token:
            answer = self.caller.post("/api/auth/login", {"username": "copilot", "password": self.password}, repeatable=True)
            self.token = answer["access_token"]
        return {"Authorization": f"Bearer {self.token}"}

    def _with_login(self, call):
        try:
            return call(self._headers())
        except PartnerSaidNo as no:
            if no.status != 401:
                raise
            return call(self._headers(fresh=True))  # our token ran out: log in again, once

    def order(self, order_id: int) -> dict:
        return self._with_login(lambda h: self.caller.get(f"/api/orders/{order_id}", headers=h))

    def refund(self, order_id: int, amount_paise: int, reason: str, approved_by: str, key: str) -> dict:
        body = {"amount_paise": amount_paise, "reason": reason, "approved_by": approved_by}
        return self._with_login(lambda h: self.caller.post(f"/api/orders/{order_id}/refunds", body, h | {"Idempotency-Key": key}, repeatable=True))


SHIPPING_CODES = {"MANF": "waiting for the courier", "INTR": "on the way", "OFD": "out for delivery", "DLVD": "delivered",
                  "UNDL": "delivery attempt failed", "LOST": "lost", "RTO": "coming back to us"}


class SwiftShip:
    """The shipping partner: an API key, short codes, and dates like 24-12-2026."""

    def __init__(self, caller: Caller, key: str) -> None:
        self.caller, self.key = caller, key

    def track(self, order_id: int) -> dict:
        raw = self.caller.get(f"/swiftship/v2/track/MRD-{order_id}", headers={"X-Api-Key": self.key})
        scans = [{"at": self._time(s["TS"]).isoformat(), "place": s["LOC"], "remark": s["REMARK"]} for s in raw["SCANS"]]
        return {
            "tracking_number": raw["AWB"],
            "status": SHIPPING_CODES.get(raw["STATUS_CD"], f"unknown code {raw['STATUS_CD']}"),  # partners add codes without telling you
            "promised_on": self._day(raw["PROMISED_DT"]), "delivered_on": self._day(raw.get("DELIVERED_DT")),
            "last_moved_on": max(s["at"] for s in scans)[:10] if scans else None, "scans": scans}

    @staticmethod
    def _time(text: str) -> datetime:
        return datetime.strptime(text, "%d-%m-%Y %H:%M")

    @staticmethod
    def _day(text: str | None) -> date | None:
        return datetime.strptime(text, "%d-%m-%Y").date() if text else None


class DeskPoint:
    """The CRM. It wants OAuth: trade a client id and a secret for a token that lives ten minutes."""

    def __init__(self, caller: Caller, client: str, secret: str, clock=time.time) -> None:
        self.caller, self.client, self.secret, self.clock = caller, client, secret, clock
        self.token, self.expires = "", 0.0

    def _headers(self) -> dict:
        if self.clock() > self.expires - 60:  # renew one minute early, so that a token never dies in the middle of a call
            answer = self.caller.post("/deskpoint/oauth/token", {"grant_type": "client_credentials", "client_id": self.client,
                                                                 "client_secret": self.secret}, repeatable=True)
            self.token, self.expires = answer["access_token"], self.clock() + answer["expires_in"]
        return {"Authorization": f"Bearer {self.token}"}

    def contact(self, customer_id: int) -> dict:
        return self.caller.get(f"/deskpoint/v1/contacts/{customer_id}", headers=self._headers())

    def add_note(self, customer_id: int, text: str, key: str) -> dict:
        """external_id lets the CRM see that a repeated note is the same note."""
        return self.caller.post(f"/deskpoint/v1/contacts/{customer_id}/notes", {"text": text, "external_id": key}, self._headers(), repeatable=True)


class Policies:
    """Module 5. We pass on the login of the person who asks, so the copilot shows only what that person may read."""

    def __init__(self, caller: Caller) -> None:
        self.caller = caller

    def ask(self, question: str, token: str) -> dict:
        return self.caller.post("/copilot/ask", {"question": question}, {"Authorization": f"Bearer {token}"}, repeatable=True)
