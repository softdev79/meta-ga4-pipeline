import httpx2
import pytest

from agent.calling import Breaker, Caller, PartnerDown, PartnerSaidNo


def caller(answers, **options):
    """A partner that gives these answers, one after the other."""
    waits, seen = [], []

    def partner(request):
        seen.append(request)
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return httpx2.Response(answer, json={"detail": "said the partner"}, headers={"Retry-After": "2"} if answer == 429 else {})
    c = Caller("Partner", http=httpx2.Client(base_url="http://partner", transport=httpx2.MockTransport(partner)), sleep=waits.append, **options)
    return c, waits, seen


def test_one_bad_moment_is_invisible():
    c, waits, seen = caller([503, httpx2.ConnectTimeout("slow"), 200])
    assert c.get("/x") == {"detail": "said the partner"} and len(seen) == 3 and len(waits) == 2


def test_three_bad_moments_are_an_error():
    c, _, seen = caller([503, 503, 503, 200])
    with pytest.raises(PartnerDown, match="answered 503"):
        c.get("/x")
    assert len(seen) == 3


def test_a_clear_no_is_not_repeated():
    c, _, seen = caller([404, 200])
    with pytest.raises(PartnerSaidNo) as no:
        c.get("/x")
    assert no.value.status == 404 and len(seen) == 1


def test_a_post_is_repeated_only_if_that_is_safe():
    c, _, seen = caller([503, 200])
    with pytest.raises(PartnerDown):
        c.post("/pay", {})
    assert len(seen) == 1
    c, _, seen = caller([503, 200])
    assert c.post("/pay", {}, repeatable=True) and len(seen) == 2


def test_too_many_requests_means_wait_as_long_as_they_say():
    c, waits, _ = caller([429, 200])
    c.get("/x")
    assert waits[0] >= 2


def test_circuit_breaker_opens_rests_and_tries_again():
    time = [0.0]
    c, _, seen = caller([500] * 5 + [200, 200], tries=1, breaker=Breaker(limit=5, pause=30, clock=lambda: time[0]))
    for _ in range(5):
        with pytest.raises(PartnerDown):
            c.get("/x")
    with pytest.raises(PartnerDown, match="resting"):
        c.get("/x")
    assert len(seen) == 5  # the sixth call never left our computer
    time[0] = 31
    assert c.get("/x") and c.get("/x")
