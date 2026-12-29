"""Each test gets its own copy of a small seeded database, so tests never disturb each other.

Set TEST_POSTGRES_URL=postgresql+psycopg://... to run the same tests against PostgreSQL.
"""
import os
import shutil
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.config import Settings
from app.db import Base, Database
from app.main import create_app
from app.seed import from_generator, seed

POSTGRES = os.getenv("TEST_POSTGRES_URL")
DATA = from_generator(small=True)


@pytest.fixture(scope="session")
def template(tmp_path_factory):
    path = tmp_path_factory.mktemp("db") / "template.db"
    db = Database(f"sqlite:///{path}")
    db.create_tables()
    seed(db, DATA, "test-password")
    db.engine.dispose()  # folds the write-ahead log into the file, so a plain copy is complete
    return path


@pytest.fixture
def database_url(template, tmp_path):
    if not POSTGRES:
        shutil.copy(template, tmp_path / "test.db")
        return f"sqlite:///{tmp_path}/test.db"
    db = Database(POSTGRES)
    with db.engine.begin() as con:
        con.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public"))
    Base.metadata.create_all(db.engine)
    seed(db, DATA, "test-password")
    db.engine.dispose()
    return POSTGRES


@pytest.fixture
def app(database_url):
    return create_app(Settings(database_url=database_url, relay_seconds=0.02, log_level="CRITICAL", _env_file=None))


class Api:
    """`api("sofia").post(...)` is a request made by Sofia."""

    def __init__(self, client: TestClient):
        self.client, self.tokens = client, {}

    def __call__(self, user: str) -> "As":
        if user not in self.tokens:
            answer = self.client.post("/api/auth/login", json={"username": user, "password": "test-password"})
            self.tokens[user] = answer.json()["access_token"]
        return As(self.client, self.tokens[user])


class As:
    def __init__(self, client, token):
        self.client, self.token = client, token

    def get(self, path, **params):
        return self.client.get("/api" + path, params=params, headers={"Authorization": f"Bearer {self.token}"})

    def post(self, path, body=None, key=None):
        return self.client.post("/api" + path, json=body, headers={"Authorization": f"Bearer {self.token}", "Idempotency-Key": key or uuid.uuid4().hex})


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client


@pytest.fixture
def api(client):
    return Api(client)


@pytest.fixture
def item(api):
    """A product with plenty of stock in BLR."""
    return next(r for r in api("priya").get("/stock", warehouse="BLR", limit=500).json() if r["available"] > 50 and r["for_sale"])


@pytest.fixture
def new_order(api, item):
    def make(quantity=2, method="upi", **more):
        body = {"customer_id": 1, "payment_method": method, "warehouse": "BLR", "lines": [{"sku": item["sku"], "quantity": quantity}], **more}
        answer = api("sofia").post("/orders", body)
        assert answer.status_code == 201, answer.text
        return answer.json()
    return make


@pytest.fixture
def gateway(client, api, app):
    """Send a correctly signed gateway message. Returns the HTTP answer."""
    import json
    import time

    from app.services.payments import sign

    def call(kind, reference, amount, event_id=None, *, signature=None, age=0):
        body = json.dumps({"event_id": event_id or uuid.uuid4().hex, "type": kind, "reference": reference, "amount_paise": amount}).encode()
        secret = app.state.settings.webhook_secret.get_secret_value()
        headers = {"X-Meridian-Signature": signature or sign(secret, body, int(time.time()) - age)}
        return client.post("/api/payments/webhook", content=body, headers=headers)
    return call


@pytest.fixture
def paid_order(api, new_order, gateway):
    def make(**kwargs):
        order = new_order(**kwargs)
        payment = api("sofia").post(f"/orders/{order['id']}/payments").json()
        assert gateway("payment.captured", payment["gateway_ref"], payment["amount_paise"]).json() == {"result": "paid"}
        return api("sofia").get(f"/orders/{order['id']}").json()
    return make


def stock_of(api, item):
    return next(r for r in api("priya").get("/stock", warehouse=item["warehouse"], q=item["sku"]).json() if r["sku"] == item["sku"])
