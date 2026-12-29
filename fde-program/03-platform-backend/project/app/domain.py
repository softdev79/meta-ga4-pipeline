"""The rules of the business, with no database and no web framework in sight. That makes them easy to test and to read.

    placed --> paid --> picking --> packed --> shipped --> delivered --> returned
       \\________\\__________\\__________\\--> cancelled
"""
from __future__ import annotations

from .errors import Problem

MOVES: dict[str, set[str]] = {
    "placed": {"paid", "cancelled"},
    "paid": {"picking", "cancelled"},
    "picking": {"packed", "cancelled"},
    "packed": {"shipped", "cancelled"},
    "shipped": {"delivered"},
    "delivered": {"returned"},
    "cancelled": set(),
    "returned": set(),
}

# Who may ask for each move. "paid" is missing on purpose: only a signed message from the payment gateway can do that.
ALLOWED_ROLES: dict[str, set[str]] = {
    "picking": {"ops", "manager"}, "packed": {"ops", "manager"}, "shipped": {"ops", "manager"},
    "delivered": {"ops", "manager"}, "cancelled": {"support", "manager"}, "returned": {"support", "manager"},
}


def next_moves(status: str, payment_method: str) -> set[str]:
    moves = set(MOVES[status])
    if status == "placed" and payment_method == "cod":  # cash on delivery is packed before it is paid
        moves = {"picking", "cancelled"}
    return moves


def moves_for(status: str, payment_method: str, role: str) -> list[str]:
    """What this person can do right now. The dashboard draws one button for each."""
    return sorted(m for m in next_moves(status, payment_method) if role in ALLOWED_ROLES.get(m, set()))


def check_move(status: str, payment_method: str, to: str, role: str) -> None:
    if to not in MOVES:
        raise Problem(422, "unknown_status", f"There is no status called {to!r}.")
    if to not in next_moves(status, payment_method):
        possible = ", ".join(sorted(next_moves(status, payment_method))) or "nothing, this is a final state"
        raise Problem(409, "move_not_allowed", f"An order that is {status!r} cannot become {to!r}. Possible: {possible}.")
    if role not in ALLOWED_ROLES.get(to, set()):
        raise Problem(403, "role_not_allowed", f"The role {role!r} may not move an order to {to!r}.")


def line_total(unit_price_paise: int, quantity: int, discount_pct: int) -> int:
    return round(unit_price_paise * quantity * (100 - discount_pct) / 100)
