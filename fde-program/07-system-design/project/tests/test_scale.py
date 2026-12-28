"""Do the simulations show what the lessons say they show?"""
import pytest

from scale import backlog, balancer, cache, limiter, retries, ring, shards
from scale.estimate import estimate


def test_the_envelope():
    e = estimate()
    assert (e["normal_rps"], e["peak_rps"], e["copies_without_cache"], e["copies_with_cache"]) == (40, 2000, 26, 2)


def test_a_slow_server_hurts_only_strategies_that_do_not_look():
    blind, seeing = balancer.simulate(balancer.round_robin), balancer.simulate(balancer.two_choices)
    assert blind["p99"] > 50 * seeing["p99"] and seeing["slow_share"] < 0.05


def test_cache_size_and_lifetime():
    assert cache.hit_rate(500, visits=40_000) > 0.4  # one percent of the products answers nearly half of the visits
    assert cache.lifetime(60, 2000) > cache.lifetime(60, 40) + 0.2  # more traffic makes a cache better


def test_stampede():
    naive, one, stale = (cache.stampede(m) for m in ("naive", "one", "stale"))
    assert naive["at_once"] > 250 and one["at_once"] == stale["at_once"] == 1 and stale["slow"] < one["slow"] / 2
    assert max(cache.expiry(0.2)[1:]) < max(cache.expiry(0)[1:]) / 2


def test_ring_moves_little():
    four, five = [f"c{i}" for i in range(4)], [f"c{i}" for i in range(5)]
    a, b = ring.Ring(four), ring.Ring(five)
    assert ring.moved(a.server, b.server) < 0.25 < 0.75 < ring.moved(lambda k: ring.modulo(k, four), lambda k: ring.modulo(k, five))
    assert all(b.server(k) in (a.server(k), "c4") for k in ring.KEYS[:2000])  # keys move only to the new server


def test_only_the_fixed_window_can_be_tricked():
    clever = [59 + i / 100 for i in range(200)]
    let = {name: len(limiter.let_in(make(), clever)) for name, make in limiter.LIMITERS.items()}
    assert let == {"fixed window": 200, "sliding window": 100, "token bucket": 23}


def test_backoff_and_jitter():
    assert retries.outage("at once")["worst"] > 2 * retries.outage("backoff")["worst"]
    assert retries.everybody_at_once("jitter")["last"] < 30 < retries.everybody_at_once("backoff")["last"]


def test_backlog():
    slow, scaled = backlog.drain(2, 7), backlog.drain(2, 7, scale_to=25)
    assert max(n for n, _ in slow) > 10 * max(n for n, _ in scaled)
    assert backlog.impatient(200)["useful"] > 5 * backlog.impatient(None)["useful"]


@pytest.fixture
def shop(tmp_path):
    shop = shards.Orders(tmp_path, 4)
    yield shop
    for db in shop.dbs:
        db.close()


def test_order_numbers_are_unique_sorted_and_know_their_bucket():
    numbers = shards.OrderNumbers()
    made = [numbers.new(i % 64) for i in range(20_000)]
    assert len(set(made)) == 20_000 and [n >> 22 for n in made] == sorted(n >> 22 for n in made) and [numbers.bucket(n) for n in made[:64]] == list(range(64))


def test_moving_a_bucket_loses_nothing(shop):
    ids = [shop.place(c, 100 * c) for c in range(1, 2001)]
    shop.add_databases(1)
    moved = sum(shop.move(b, 4) for b in range(0, 64, 5))
    assert 200 < moved < 700 and all(shop.get(i) for i in ids)
    assert [r[0] for r in shop.latest(20)] == sorted(ids, reverse=True)[:20]
    assert shop.of_customer(7) == [shop.get(ids[6])]


def test_a_bad_copy_is_noticed(shop):
    order = shop.place(1, 500)
    bucket = shards.bucket_of(1)
    to = (shop.read[bucket] + 1) % 4
    shop.dbs[to].execute("INSERT INTO orders VALUES (?, ?, 1, 999)", (order, bucket))  # rubbish from an earlier try
    with pytest.raises(RuntimeError, match="the copy is different"):
        shop.move(bucket, to)
    assert shop.get(order)[3] == 500  # we still read from the old database
