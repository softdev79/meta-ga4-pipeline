import pytest

import sums.__main__ as sums


def test_parts_in_a_row_get_worse_and_copies_get_better():
    assert sums.in_a_row(0.99, 0.99) == pytest.approx(0.9801) and sums.side_by_side(0.99) == pytest.approx(0.9999)


def test_a_month_of_99_9_allows_43_minutes():
    assert "43 minutes" in sums.budget(99.9) and "103,680 of 103,680,000" in sums.budget(99.9)


def test_the_burn_rate_alarm_sees_every_trouble_and_never_calls_for_nothing():
    rows = [r.split("  ") for r in sums.alarms().splitlines() if r.startswith("burn rate")]
    assert "not seen" not in " ".join(rows[0]) and rows[0][-1]
    cells = [c.strip() for c in rows[0] if c.strip()]
    assert cells[2] == "0"


def test_own_hands_of_servers_hurt_fewer_customers():
    lines = sums.cells().splitlines()
    gone = [float(line.split()[-2].rstrip("%")) for line in lines if line.startswith(("everybody", "4 cells", "each"))]
    assert gone[0] == 100 and gone[1] == pytest.approx(25, abs=1) and gone[2] < 5


def test_the_important_requests_survive_the_overload():
    last = next(line for line in sums.overload().splitlines() if line.startswith("the unimportant"))
    shares = [int(x.rstrip("%")) for x in last.split()[-5:]]
    assert shares[0] >= 99 and shares[1] >= 99 and shares[-1] <= 5
