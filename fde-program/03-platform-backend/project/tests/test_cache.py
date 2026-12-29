import pytest

from app.cache import Cache


class Notepad(dict):
    """Looks like a Redis client."""

    def __init__(self):
        self.broken, self.asked = False, 0

    def get(self, name):
        self.asked += 1
        if self.broken:
            raise TimeoutError
        return dict.get(self, name)

    def set(self, name, value, ex):
        self.asked += 1
        if self.broken:
            raise TimeoutError
        self[name] = value


@pytest.fixture
def cache():
    now = [100.0]
    c = Cache(None, clock=lambda: now[0])
    c.store, c.now = Notepad(), now
    return c


def test_without_an_address_everything_is_calculated():
    times = []
    cache = Cache(None)
    assert [cache.remember("x", 3, lambda: times.append(1) or {"n": len(times)})["n"] for _ in range(3)] == [1, 2, 3]


def test_the_second_question_does_no_work(cache):
    times = []
    for _ in range(5):
        assert cache.remember("x", 3, lambda: times.append(1) or {"n": 7}) == {"n": 7}
    assert len(times) == 1


def test_a_broken_cache_never_stops_the_shop(cache):
    cache.store.broken = True
    assert cache.remember("x", 3, lambda: {"n": 1}) == {"n": 1}
    asked = cache.store.asked
    assert cache.remember("x", 3, lambda: {"n": 2}) == {"n": 2}
    assert cache.store.asked == asked, "after a trouble we do not wait for it again and again"
    cache.store.broken, cache.now[0] = False, 111
    cache.remember("x", 3, lambda: {"n": 3})
    assert cache.remember("x", 3, lambda: {"n": 4}) == {"n": 3}


def test_the_dashboard_numbers_come_from_the_cache(app, api):
    app.state.cache.store = Notepad()
    first = api("arjun").get("/ops/kpis").json()
    second = api("arjun").get("/ops/kpis").json()
    assert first == second and first["as_of"]
