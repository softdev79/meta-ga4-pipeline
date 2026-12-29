import json

import pytest
from sqlalchemy import text

from conftest import FakeSource, customer, order, product
from meridian_ingest import normalise
from meridian_ingest.pipeline import TooManyBadRecords, replay, run


def rows(target, sql):
    with target.engine.connect() as con:
        return [tuple(r) for r in con.execute(text(sql))]


def snapshot(target):
    return {t: rows(target, f"SELECT * FROM {t} ORDER BY 1, 2") for t in ("customers", "products", "orders", "order_lines", "quarantine")}


def test_first_run_loads_everything(target, small_world):
    report = run(FakeSource(**small_world), target)
    assert (report.read, report.loaded, report.quarantined) == (13, 13, 0)
    assert rows(target, "SELECT COUNT(*) FROM orders") == [(10,)]


def test_second_run_does_nothing(target, small_world):
    run(FakeSource(**small_world), target)
    before = snapshot(target)
    assert run(FakeSource(**small_world), target).read == 0
    assert snapshot(target) == before


def test_a_change_in_the_legacy_system_arrives_on_the_next_run(target, small_world):
    run(FakeSource(**small_world), target)
    small_world["orders"][0] = order(1, ver=99, ORD_STAT="SHP")
    assert run(FakeSource(**small_world), target).read == 1
    assert rows(target, "SELECT status FROM orders WHERE order_id = 1") == [("shipped",)]


def test_a_bad_order_is_parked_with_its_reasons(target, small_world):
    small_world["orders"][3] = order(4, CUST_ID=777)
    report = run(FakeSource(**small_world), target)
    assert (report.loaded, report.quarantined) == (12, 1)
    [(key, reasons)] = rows(target, "SELECT source_key, reasons FROM quarantine")
    assert key == "4" and json.loads(reasons) == ["CUST_ID: customer 777 does not exist"]


def test_every_reason_is_reported_at_once(target, small_world):
    small_world["orders"][3] = order(4, CUST_ID=777, ORD_DT="31/02/2026 10:00")
    run(FakeSource(**small_world), target)
    [(reasons,)] = rows(target, "SELECT reasons FROM quarantine")
    assert json.loads(reasons) == ["ORD_DT: unreadable date '31/02/2026 10:00'", "CUST_ID: customer 777 does not exist"]


def test_a_fixed_order_leaves_quarantine_by_itself(target, small_world):
    small_world["orders"][3] = order(4, CUST_ID=777)
    run(FakeSource(**small_world), target)
    small_world["orders"][3] = order(4, ver=50)
    run(FakeSource(**small_world), target)
    assert rows(target, "SELECT * FROM quarantine") == []
    assert rows(target, "SELECT COUNT(*) FROM orders") == [(10,)]


def test_an_order_for_an_unknown_product_is_parked(target, small_world):
    small_world["products"] = [product("OTHER", 1)]
    with pytest.raises(TooManyBadRecords):
        run(FakeSource(**small_world), target, min_sample=5)


def test_the_run_stops_when_too_much_is_bad(target, small_world):
    small_world["orders"] = [order(n, TOT_AMT="1.00") for n in range(1, 11)]
    with pytest.raises(TooManyBadRecords, match="limit 5.0%"):
        run(FakeSource(**small_world), target, min_sample=5, batch_size=5)
    [(status, note)] = rows(target, "SELECT status, note FROM runs")
    assert status == "failed" and "TooManyBadRecords" in note


@pytest.mark.parametrize("crash_at", [("customers", 1), ("products", 1), ("orders", 1), ("orders", 2), ("orders", 3)])
def test_pulling_the_plug_anywhere_gives_the_same_result(tmp_path, small_world, crash_at):
    """Crash after a given batch, start again, and compare with a run that never crashed."""
    from meridian_ingest.target import Target
    clean, crashed = Target(f"sqlite:///{tmp_path}/a.db"), Target(f"sqlite:///{tmp_path}/b.db")
    run(FakeSource(**small_world), clean, batch_size=3, run_id="same")

    def plug(entity, number):
        if (entity, number) == crash_at:
            raise RuntimeError("power cut")
    with pytest.raises(RuntimeError):
        run(FakeSource(**small_world), crashed, batch_size=3, run_id="first", after_batch=plug)
    run(FakeSource(**small_world), crashed, batch_size=3, run_id="second")
    assert snapshot(crashed) == snapshot(clean)


def test_a_crash_inside_the_transaction_saves_neither_data_nor_bookmark(target, small_world, monkeypatch):
    monkeypatch.setattr(type(target), "save_checkpoint", staticmethod(lambda *a: (_ for _ in ()).throw(RuntimeError("disk full"))))
    with pytest.raises(RuntimeError):
        run(FakeSource(**small_world), target)
    assert rows(target, "SELECT COUNT(*) FROM customers") == [(0,)]
    assert target.checkpoint("customers") == 0


def test_after_a_repaired_rule_the_parked_records_can_be_checked_again(target, small_world, monkeypatch):
    small_world["orders"][2] = order(3, ORD_DT="2026.11.20 14:05")  # a new scanner with its own style
    run(FakeSource(**small_world), target)
    assert replay(target).loaded == 0
    monkeypatch.setattr(normalise, "DATE_FORMATS", (*normalise.DATE_FORMATS, "%Y.%m.%d %H:%M"))
    assert run(FakeSource(**small_world), target).read == 0  # the bookmark has passed the row, a normal run does not see it
    report = replay(target)
    assert (report.loaded, report.quarantined) == (1, 0)
    assert rows(target, "SELECT COUNT(*) FROM orders") == [(10,)] and rows(target, "SELECT COUNT(*) FROM order_lines") == [(10,)]
    assert replay(target).read == 0


def test_an_older_version_never_overwrites_a_newer_one(target):
    with target.transaction() as con:
        new = dict(customer_id=1, city="Delhi", pin_area="110xxx", email_masked=None, is_active=True, row_ver=9)
        target.upsert(con, "customers", [new])
        target.upsert(con, "customers", [new | {"city": "Pune", "row_ver": 3}])
    assert rows(target, "SELECT city FROM customers") == [("Delhi",)]


def test_duplicate_customers_collapse_to_the_newest(target):
    run(FakeSource(customers=[customer(1, 1), customer(1, 2, CITY="Nashik")]), target)
    assert rows(target, "SELECT customer_id, city FROM customers") == [(1, "Nashik")]
