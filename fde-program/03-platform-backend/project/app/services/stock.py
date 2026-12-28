"""Stock changes. The whole trick is in the WHERE clause."""
from __future__ import annotations

from sqlalchemy import select, update

from ..errors import Problem
from ..events import emit
from ..models import Product, Stock

WAREHOUSES = ("BLR", "BHI", "GGN")


def reserve(session, warehouse: str, wanted: dict[str, int]) -> list[str]:
    """Hold stock for an order. Returns the items that could not be held (empty list = success).

    The naive way is: read the stock, check it in Python, write the new number. Two customers do that at the same
    moment, both read "1 left", both succeed, and you have sold one kettle twice.

    Here the check and the change are ONE statement. The database runs them one after the other per row,
    so the second customer's WHERE no longer matches and nothing is changed.
    """
    missing = []
    for sku in sorted(wanted):  # always the same order: two orders can then never wait for each other for ever (deadlock)
        changed = session.execute(
            update(Stock)
            .where(Stock.warehouse == warehouse, Stock.sku == sku, Stock.on_hand - Stock.reserved >= wanted[sku])
            .values(reserved=Stock.reserved + wanted[sku]))
        if changed.rowcount == 0:
            missing.append(sku)
    return missing


def release(session, warehouse: str, items: dict[str, int]) -> None:
    _change(session, warehouse, items, on_hand=0, reserved=-1)


def ship(session, warehouse: str, items: dict[str, int]) -> None:
    _change(session, warehouse, items, on_hand=-1, reserved=-1)


def take_back(session, warehouse: str, items: dict[str, int]) -> None:
    _change(session, warehouse, items, on_hand=+1, reserved=0)


def _change(session, warehouse: str, items: dict[str, int], on_hand: int, reserved: int) -> None:
    for sku in sorted(items):
        session.execute(update(Stock).where(Stock.warehouse == warehouse, Stock.sku == sku).values(
            on_hand=Stock.on_hand + on_hand * items[sku], reserved=Stock.reserved + reserved * items[sku]))


def adjust(session, person, warehouse: str, sku: str, change: int, reason: str) -> Stock:
    """A person counted the shelf, or a delivery arrived."""
    stock = session.get(Stock, (warehouse, sku), with_for_update=True)
    if stock is None:
        raise Problem(404, "stock_not_found", f"{warehouse} does not stock {sku}.")
    if stock.on_hand + change < stock.reserved:
        raise Problem(409, "stock_is_reserved", f"{stock.reserved} of {stock.on_hand} are promised to customers. "
                                                f"You can remove at most {stock.available}.")
    stock.on_hand += change
    emit(session, "stock.adjusted", person.username, change=change, reason=reason, on_hand=stock.on_hand,
         stock=[{"warehouse": warehouse, "sku": sku}])
    return stock


def search(session, warehouse: str | None, low_only: bool, text: str | None, limit: int) -> list[tuple[Stock, Product]]:
    query = select(Stock, Product).join(Product, Product.sku == Stock.sku)
    if warehouse:
        query = query.where(Stock.warehouse == warehouse)
    if low_only:
        query = query.where(Stock.on_hand - Stock.reserved <= Stock.reorder_level)
    if text:
        like = f"%{text.replace('%', '').replace('_', '')}%"
        query = query.where(Product.name.ilike(like) | Product.sku.ilike(like))
    return list(session.execute(query.order_by(Stock.on_hand - Stock.reserved, Stock.sku, Stock.warehouse).limit(limit)).tuples())
