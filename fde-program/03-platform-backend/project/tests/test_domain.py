import pytest

from app import domain
from app.errors import Problem


def test_the_happy_path():
    status = "paid"
    for to in ("picking", "packed", "shipped", "delivered"):
        domain.check_move(status, "upi", to, "ops")
        status = to


@pytest.mark.parametrize("status, to", [("placed", "shipped"), ("shipped", "cancelled"), ("delivered", "picking"), ("cancelled", "paid")])
def test_impossible_moves(status, to):
    with pytest.raises(Problem) as caught:
        domain.check_move(status, "upi", to, "manager")
    assert caught.value.code == "move_not_allowed"


def test_nobody_can_mark_an_order_as_paid_by_hand():
    for role in ("ops", "support", "manager", "service"):
        with pytest.raises(Problem) as caught:
            domain.check_move("placed", "upi", "paid", role)
        assert caught.value.status == 403


def test_cash_on_delivery_is_picked_before_it_is_paid():
    domain.check_move("placed", "cod", "picking", "ops")
    with pytest.raises(Problem):
        domain.check_move("placed", "upi", "picking", "ops")


def test_buttons_match_the_rules():
    """moves_for() feeds the dashboard. It must never offer something check_move() would refuse, or hide something it allows."""
    for status in domain.MOVES:
        for method in ("upi", "cod"):
            for role in ("ops", "support", "manager", "service"):
                offered = domain.moves_for(status, method, role)
                for to in domain.MOVES:
                    try:
                        domain.check_move(status, method, to, role)
                        allowed = True
                    except Problem:
                        allowed = False
                    assert allowed == (to in offered)


def test_every_status_can_reach_an_end():
    def ends(status, seen=()):
        moves = domain.MOVES[status]
        return not moves or any(ends(m, (*seen, status)) for m in moves if m not in seen)
    assert all(ends(status) for status in domain.MOVES)
