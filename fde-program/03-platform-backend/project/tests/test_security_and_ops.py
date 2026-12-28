import base64
import json
import re

import pytest

from app.config import Settings
from app.security import Person, hash_password, make_token, password_matches

SECRET = Settings(_env_file=None).jwt_secret.get_secret_value()


def test_passwords_are_never_stored_readable():
    stored = hash_password("meridian")
    assert "meridian" not in stored and stored != hash_password("meridian")
    assert password_matches("meridian", stored) and not password_matches("Meridian", stored)


def test_unknown_user_and_wrong_password_look_the_same(client):
    answers = [client.post("/auth/login", json={"username": u, "password": "x"}) for u in ("priya", "nobody")]
    assert answers[0].json() == answers[1].json() and {a.status_code for a in answers} == {401}


def unsigned(claims):
    def part(x):
        return base64.urlsafe_b64encode(json.dumps(x).encode()).rstrip(b"=").decode()
    return f"{part({'alg': 'none', 'typ': 'JWT'})}.{part(claims)}."


@pytest.mark.parametrize("token, code", [
    (make_token(Person("priya", "manager"), SECRET, -1), "token_expired"),
    (make_token(Person("priya", "manager"), "another-secret-of-a-decent-length-here", 10), "token_invalid"),
    (unsigned({"sub": "priya", "role": "manager", "exp": 9999999999, "iss": "meridian"}), "token_invalid"),
    ("garbage", "token_invalid"),
])
def test_bad_tokens(client, token, code):
    answer = client.get("/orders", headers={"Authorization": f"Bearer {token}"})
    assert (answer.status_code, answer.json()["code"]) == (401, code)


def test_every_route_needs_a_login_except_a_short_list(app, client):
    open_routes = {"/auth/login", "/payments/webhook", "/healthz", "/readyz", "/metrics", "/openapi.json", "/docs", "/redoc", "/docs/oauth2-redirect"}
    for path, methods in app.openapi()["paths"].items():
        for method in methods:
            if path not in open_routes:
                answer = client.request(method, re.sub(r"\{.*?\}", "1", path), json={}, headers={"Idempotency-Key": "12345678"})
                assert answer.status_code == 401, f"{method.upper()} {path} answered {answer.status_code} without a login"


def test_production_refuses_the_demo_secrets():
    with pytest.raises(ValueError, match="demo value"):
        Settings(env="prod", _env_file=None)


def test_request_id_travels_with_the_request(client, api, new_order):
    assert client.get("/healthz", headers={"X-Request-ID": "abc-12345"}).headers["x-request-id"] == "abc-12345"
    assert client.get("/healthz", headers={"X-Request-ID": "bad\tvalue"}).headers["x-request-id"] != "bad\tvalue"


def test_metrics_use_route_patterns_not_order_numbers(client, api, new_order):
    order = new_order()
    api("priya").get(f"/orders/{order['id']}")
    text = client.get("/metrics").text
    assert 'route="/orders/{order_id}"' in text and str(order["id"]) not in text


def test_ready_says_no_when_the_database_is_gone(app, client, monkeypatch):
    assert client.get("/readyz").json() == {"status": "ready"}

    def broken():
        raise ConnectionError
    monkeypatch.setattr(app.state.db, "read", broken)
    assert client.get("/readyz").status_code == 503
    assert client.get("/healthz").status_code == 200


def test_kpis_add_up(api, new_order):
    before = api("priya").get("/ops/kpis").json()
    order = new_order()
    after = api("priya").get("/ops/kpis").json()
    assert (sum(before["by_status"].values()), sum(after["by_status"].values())) == (200, 201)
    assert after["orders_24h"] == before["orders_24h"] + 1
    assert after["value_24h_paise"] == before["value_24h_paise"] + order["total_paise"]
