"""python -m pytest tests                     your portal.py
PORTAL=solution python -m pytest tests       the solution

The ten "hole" tests are red until you close the hole. The "normal use" tests are green from the start and must stay green: a portal that refuses everybody is safe, but useless."""
import importlib
import json
import os
import socket
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import attack
import run

portal = importlib.import_module("solution.portal" if os.environ.get("PORTAL") == "solution" else "portal")
attack.KEYS = f"http://127.0.0.1:{run.keys_service(0)}/latest/meta-data/iam/security-credentials/portal-server"


@pytest.fixture
def ask(tmp_path, monkeypatch):
    monkeypatch.setattr(portal, "DB", tmp_path / "portal.db")
    portal.new_database()
    client = TestClient(portal.app, raise_server_exceptions=False)

    def ask(method: str, path: str, body: dict | None = None, token: str = "") -> tuple[int, str]:
        answer = client.request(method, path, json=body, headers={"Authorization": f"Bearer {token}"})
        return answer.status_code, answer.text
    return ask


@pytest.mark.parametrize("n", attack.HOLES)
def test_hole_is_closed(n, ask):
    extra = {"stolen": [r["password"] for r in portal.sql("SELECT password FROM users")]} if n == 4 else {}
    got = attack.HOLES[n](ask, **extra)
    assert got is None, f"{attack.HOLES[n].__doc__}. The attacker got: {got}"


def test_normal_use_log_in(ask):
    assert attack.log_in(ask) and not attack.log_in(ask, password="wrong")
    assert ask("GET", "/invoices")[0] == 401


def test_normal_use_own_invoices(ask):
    token = attack.log_in(ask)
    assert [i["number"] for i in json.loads(ask("GET", "/invoices", token=token)[1])] == ["ST-2031", "ST-2032"]
    assert json.loads(ask("GET", "/invoices/101", token=token)[1])["number"] == "ST-2031" and ask("GET", "/invoices/999", token=token)[0] == 404


def test_normal_use_change_the_phone_number(ask):
    token = attack.log_in(ask)
    assert json.loads(ask("PATCH", "/me", {"phone": "9811122233"}, token)[1])["phone"] == "9811122233"


def test_normal_use_messages_reach_the_staff_and_only_the_staff(ask):
    token = attack.log_in(ask)
    assert ask("POST", "/messages", {"text": "The delivery comes at 9 & not at 11"}, token)[0] == 201
    status, page = ask("GET", "/staff/messages", token=attack.log_in(ask, "neha", "Vf9#kelp-Tram-61"))
    assert status == 200 and "The delivery comes at 9 &" in page and ask("GET", "/staff/messages", token=token)[0] == 403


def test_normal_use_download_the_price_list(ask):
    assert "Price list" in ask("GET", "/download?file=price-list.txt")[1]


def test_normal_use_a_logo_from_the_internet(ask, monkeypatch):
    monkeypatch.setattr(portal, "fetch", lambda url: b"PNG a nice logo")
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [(2, 1, 6, "", ("93.184.215.14", 443))])
    status, text = ask("POST", "/logo", {"url": "https://www.example.com/logo.png"}, attack.log_in(ask))
    assert status == 200 and json.loads(text)["bytes"] == 15
