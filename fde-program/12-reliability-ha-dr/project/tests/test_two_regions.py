"""The order desk in two regions, with the pretend table. Real DynamoDB behaves the same way for these calls."""
import json
import time

import drill
import pytest

import handler


@pytest.fixture
def regions(monkeypatch):
    monkeypatch.setattr(drill.PretendTable, "LAG", 0.05)
    return drill.pretend_regions()


def order(region, key="abcdefgh-1", **changes):
    return region.send("POST", "/orders", {"customer": 17, "sku": "MR-APP-0073", "quantity": 2} | changes, key)


def test_the_same_key_gives_the_same_order_in_the_same_region(regions):
    first, second = order(regions[0]), order(regions[0])
    assert (first[0], second[0]) == (201, 200) and first[1]["id"] == second[1]["id"]


def test_both_regions_make_the_same_number_so_there_is_only_one_order_in_the_end(regions):
    assert order(regions[0])[1]["id"] == order(regions[1])[1]["id"]      # the second one did not know the first one yet
    time.sleep(0.2)
    assert [r.table.ids("order-") for r in regions][0] == [r.table.ids("order-") for r in regions][1] and len(regions[0].table.ids("order-")) == 1


def test_another_customer_with_the_same_key_gets_another_order(regions):
    assert order(regions[0])[1]["id"] != order(regions[0], customer=18)[1]["id"]


@pytest.mark.parametrize("bad", [{"quantity": 0}, {"quantity": "many"}, {"sku": "../../etc/passwd"}, {"customer": None}])
def test_nonsense_is_refused(regions, bad):
    assert order(regions[0], **bad)[0] == 422


def test_an_order_without_a_key_is_refused(regions):
    assert order(regions[0], key="")[0] == 422


def test_an_order_can_be_read_in_the_other_region_a_little_later(regions, monkeypatch):
    monkeypatch.setattr(drill.PretendTable, "LAG", 0.3)
    id = order(regions[0])[1]["id"]
    assert regions[1].send("GET", f"/orders/{id}")[0] == 404
    time.sleep(0.5)
    status, answer = regions[1].send("GET", f"/orders/{id}")
    assert status == 200 and answer["region"] == "us-east-1" and answer["answered_by"] == "us-west-2"


def test_nothing_is_lost_when_a_region_dies_and_comes_back(regions):
    app = drill.App(regions)
    ids = [app.order(n)["id"] for n in range(5)]
    regions[0].broken(True)
    ids += [app.order(n)["id"] for n in range(5, 10)]
    regions[0].broken(False)
    time.sleep(0.5)
    assert None not in ids and set(regions[0].table.ids("order-")) == set(regions[1].table.ids("order-")) == set(ids)


def test_one_shelf_for_two_regions_sells_too_much_and_two_shelves_do_not(regions, capsys, monkeypatch):
    monkeypatch.setattr(drill.PretendTable, "LAG", 0.5)
    drill.last_pieces(regions)
    out = capsys.readouterr().out
    assert "Together 20, and we had 10." in out and "Together 10, and we had 10." in out


def test_the_lambda_answers_503_when_the_drill_breaks_it(monkeypatch):
    monkeypatch.setenv("BROKEN", "yes")
    assert handler.main({"requestContext": {"http": {"method": "GET"}}}, None)["statusCode"] == 503


def test_the_lambda_speaks_the_language_of_function_urls(monkeypatch):
    table = drill.PretendTable()
    table.other = drill.PretendTable()
    monkeypatch.setattr(handler, "_table", table)
    event = {"rawPath": "/orders", "headers": {"idempotency-key": "abcdefgh-1"}, "body": json.dumps({"customer": 1, "sku": "MR-APP-0073", "quantity": 1}), "requestContext": {"http": {"method": "POST"}}}
    answer = handler.main(event, None)
    assert answer["statusCode"] == 201 and json.loads(answer["body"])["status"] == "placed"
