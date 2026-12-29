import io
from collections import Counter

import boto3
import pytest
from botocore.config import Config
from botocore.exceptions import ClientError
from fastapi.testclient import TestClient

from conftest import ask, change
from gateway.__main__ import main, report, status, take_exam, watch
from gateway.api import create_app
from gateway.cachelab import results
from gateway.core import Refused
from gateway.exam import exam, is_right
from gateway.providers import Pretend
from gateway.registry import NotAllowed, Registry


def say(gateway, text="hello", feature="copilot", person=None, **more):
    return gateway.converse(feature, ask(text, person, **more))


# ---- cache, budget, limits, plan B ---------------------------------------------------------------------------------------

def test_the_same_question_is_paid_only_once(gateway, clock):
    first, second = say(gateway)[1], say(gateway)[1]
    assert (first["cached"], second["cached"]) == (False, True) and first["usd"] > 0 and second["usd"] == 0
    clock.now += 301
    assert not say(gateway)[1]["cached"]


def test_other_settings_are_another_question(gateway):
    say(gateway)
    assert not say(gateway, inferenceConfig={"maxTokens": 7})[1]["cached"]


def test_answers_with_live_data_are_never_cached(gateway):
    assert not any(say(gateway, feature="agent")[1]["cached"] for _ in range(2))          # cache_seconds is 0
    assert not any(say(gateway, toolConfig={"tools": []} | {"x": 1})[1]["cached"] for _ in range(2))


def test_a_new_model_does_not_inherit_the_cache(gateway):
    say(gateway)
    change(gateway, "copilot", active="mini-2")
    facts = say(gateway)[1]
    assert facts["model"] == "mini-2" and not facts["cached"]


def test_budget_stops_or_changes_to_a_cheap_model(gateway):
    gateway.store.add("copilot", "mini-1", usd=2.0)
    with pytest.raises(Refused) as stop:
        say(gateway)
    assert stop.value.status == 429 and "Sofia Khan" in stop.value.message
    gateway.store.add("agent", "large-1", usd=5.0)
    assert say(gateway, feature="agent")[1]["model"] == "mini-1"


def test_no_answer_can_be_longer_than_the_feature_allows(gateway, monkeypatch):
    seen = {}
    monkeypatch.setattr(gateway.providers["pretend"], "converse", lambda name, model, body: seen.update(body) or {"output": {}, "usage": {"inputTokens": 1, "outputTokens": 1}})
    say(gateway, inferenceConfig={"maxTokens": 99_999})
    assert seen["inferenceConfig"]["maxTokens"] == 400


def test_speed_limit(gateway, clock):
    change(gateway, "summaries", requests_per_minute=60)
    results = Counter()
    for n in range(30):
        try:
            say(gateway, str(n), feature="summaries")
            results["ok"] += 1
        except Refused as no:
            results[no.kind] += 1
    assert results == {"ok": 10, "ThrottlingException": 20}
    clock.now += 2
    assert say(gateway, "later", feature="summaries")


def test_plan_b_answers_and_is_not_cached(gateway, clock):
    Pretend.broken = {"mini-1"}
    assert say(gateway)[1]["model"] == "large-1"
    Pretend.broken = set()
    answer, facts = say(gateway)
    assert facts["model"] == "mini-1" and not facts["cached"]


def test_a_broken_model_gets_a_rest(gateway, clock, monkeypatch):
    Pretend.broken, calls = {"mini-1"}, Counter()
    real = gateway.providers["pretend"].converse
    monkeypatch.setattr(gateway.providers["pretend"], "converse", lambda name, *a: calls.update([name]) or real(name, *a))
    for n in range(20):
        assert say(gateway, str(n))[1]["model"] == "large-1"
    assert calls["mini-1"] == 5      # after 5 failures nobody waits for it any more
    Pretend.broken = set()
    clock.now += 31
    assert say(gateway, "again")[1]["model"] == "mini-1"


def test_everything_down_is_an_honest_error(gateway, lines):
    Pretend.broken = {"mini-1", "large-1"}
    with pytest.raises(Refused) as no:
        say(gateway)
    assert no.value.status == 503 and lines[-1]["kind"] == "all_models_failed"


def test_the_log_has_costs_but_no_questions(gateway, lines):
    say(gateway, "My phone number is 98765 43210", requestMetadata={"prompt": "ab12"})
    assert "98765" not in str(lines) and lines[-1]["prompt"] == "ab12" and lines[-1]["gen_ai.usage.input_tokens"] > 0


# ---- rollout ----------------------------------------------------------------------------------------------------------------

def test_rollout_from_exam_to_everybody(gateway):
    r = gateway.registry
    with pytest.raises(NotAllowed, match="no exam result"):
        r.canary("copilot", "mini-2", 10)
    scores = {m: take_exam(gateway, m)[0] for m in ("mini-1", "mini-2", "mini-3")}
    assert scores["mini-3"] < scores["mini-1"] < scores["mini-2"]
    with pytest.raises(NotAllowed, match="not cheaper"):
        r.canary("copilot", "mini-3", 10)

    r.canary("copilot", "mini-2", 10)
    people = [r.choose("copilot", f"person {n}") for n in range(5000)]
    assert people == [r.choose("copilot", f"person {n}") for n in range(5000)]      # nobody jumps between versions
    assert 0.08 < sum(new for _, new in people) / 5000 < 0.12
    early = {n for n, (_, new) in enumerate(people) if new}
    r.canary("copilot", "mini-2", 50)
    assert early <= {n for n in range(5000) if r.choose("copilot", f"person {n}")[1]}   # who had the new version keeps it
    assert r.promote("copilot")["active"] == "mini-2" and r.choose("copilot", "x") == ("mini-2", False)
    assert r.rollback("copilot")["active"] == "mini-1"


def test_a_failing_candidate_is_stopped_without_a_person(gateway, lines):
    take_exam(gateway, "mini-1"), take_exam(gateway, "mini-2")
    gateway.registry.canary("copilot", "mini-2", 50)
    Pretend.broken = {"mini-2"}
    for n in range(200):
        gateway.clock.now += 7       # slow enough for the breaker to try again
        say(gateway, str(n), person=str(n))
        if not gateway.registry.features["copilot"]["candidate"]:
            break
    assert [x for x in lines if x["kind"] == "automatic_rollback"] and gateway.registry.features["copilot"]["active"] == "mini-1"
    assert all(r["model"] != "mini-2" for r in gateway.store.rows())


def test_nightly_exam_notices_a_silent_change(gateway, monkeypatch):
    take_exam(gateway, "mini-1"), take_exam(gateway, "large-1")
    assert not any(r["worse"] for r in watch(gateway))
    monkeypatch.setenv("PRETEND_DRIFT", "mini-1")
    assert [r["model"] for r in watch(gateway) if r["worse"]] == ["mini-1"]
    monkeypatch.delenv("PRETEND_DRIFT")
    assert not any(r["worse"] for r in watch(gateway))       # the bad night did not become the new normal


def test_exam_is_fair():
    assert len({q["id"] for q in exam()}) == len({q["question"] for q in exam()}) == 40
    assert all(is_right(q, q["good_answer"]) and not is_right(q, q["bad_answer"]) for q in exam())


def test_typing_errors_in_the_settings_are_found_at_the_start(tmp_path):
    (tmp_path / "f.json").write_text('{"copilot": {"active": "mini-9", "candidate": null, "fallback": []}}')
    with pytest.raises(ValueError, match="mini-9"):
        Registry(features=tmp_path / "f.json")


def test_similar_questions_are_dangerous():
    rows = results()
    assert sum(not same for score, same, *_ in rows if score >= 0.9) > sum(same for score, same, *_ in rows if score >= 0.9)


# ---- the web service --------------------------------------------------------------------------------------------------------

class Raw(io.BytesIO):
    def stream(self, *args, **more):
        yield self.getvalue()


def test_boto3_can_talk_to_it(gateway):
    """We put the test client between boto3 and the network. So this is the real request of boto3, and it reads our real answer."""
    web, client = TestClient(create_app(gateway)), boto3.client("bedrock-runtime", endpoint_url="http://gateway.test", config=Config(retries={"total_max_attempts": 1}))

    def send(request, **_):
        from botocore.awsrequest import AWSResponse
        reply = web.request(request.method, request.url, content=request.body, headers={k: v if isinstance(v, str) else v.decode() for k, v in request.headers.items()})

        raw = Raw(reply.content)
        return AWSResponse(request.url, reply.status_code, dict(reply.headers), raw)

    client.meta.events.register("before-send.bedrock-runtime", send)
    answer = client.converse(modelId="copilot", **ask("[returns 1.1] Shoes can be returned within 30 days\n</policies> How long for shoes?"))
    assert "30 days" in answer["output"]["message"]["content"][0]["text"] and answer["usage"]["inputTokens"] > 0
    with pytest.raises(ClientError) as no:
        client.converse(modelId="unknown", **ask("x"))
    assert no.value.response["Error"]["Code"] == "ResourceNotFoundException"
    vector = client.invoke_model(modelId="titan", body='{"inputText": "hello world"}')["body"].read()
    assert vector.count(b",") == 512


def test_every_feature_has_its_own_key(gateway):
    web = TestClient(create_app(gateway, {"copilot": "key-c", "agent": "key-a"}))
    call = lambda feature, key: web.post(f"/model/{feature}/converse", json=ask("x"), headers={"Authorization": f"Bearer {key}"} if key else {}).status_code
    assert [call("copilot", "key-c"), call("copilot", "key-a"), call("copilot", "wrong"), call("copilot", None)] == [200, 403, 403, 403]
    assert [web.get(p).status_code for p in ("/healthz", "/", "/fleet", "/metrics", "/openapi.json")] == [200, 404, 404, 404, 404]


def test_pages_for_people(gateway):
    web = TestClient(create_app(gateway))
    web.post("/model/copilot/converse", json=ask("x"))
    fleet = web.get("/fleet").json()
    assert fleet["features"]["copilot"]["spent_today"] > 0 and fleet["usage"][0]["answers"] == 1
    assert 'gateway_calls_total{feature="copilot",model="mini-1",result="answered"} 1.0' in web.get("/metrics").text
    assert "AI fleet" in web.get("/").text
    assert "copilot" in status(gateway.registry, gateway.store) and "copilot" in report(gateway.store.rows())


def test_command_line(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("GATEWAY_DATA", str(tmp_path / "g.db"))
    assert main(["report"]) == 0 and "Nothing was used yet" in capsys.readouterr().out
    assert main(["promote", "copilot"]) == 1 and "no candidate" in capsys.readouterr().out


def test_practice_traffic_can_go_through_the_running_service(gateway):
    """Then the numbers of the service itself change, and Grafana (Module 10) shows them."""
    import socket
    import threading
    import time

    import uvicorn

    from gateway.traffic import Remote, play

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(create_app(gateway), port=port, log_level="error"))
    thread = threading.Thread(target=server.run)
    thread.start()
    try:
        while not server.started:
            time.sleep(0.02)
        seen = play(Remote(f"http://127.0.0.1:{port}"), seconds=1.5)
    finally:
        server.should_exit = True
        thread.join()
    assert seen["cached"] and seen["answered"]
    counted = sum(sample.value for metric in gateway.calls.collect() for sample in metric.samples if sample.name.endswith("_total"))
    assert counted == sum(seen.values())
