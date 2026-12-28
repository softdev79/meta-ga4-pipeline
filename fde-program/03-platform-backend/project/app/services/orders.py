"""Orders: place, find, move along."""
from __future__ import annotations

import hashlib
import json

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from .. import domain
from .. import observability as obs
from ..db import Database, utcnow
from ..errors import Problem
from ..events import emit
from ..models import Customer, IdempotencyKey, Order, OrderLine, Payment, Product, Refund, Stock
from ..schemas import OrderIn
from ..security import Person
from . import stock


def once(db: Database, owner: str, key: str, request: dict, action) -> tuple[dict, bool]:
    """Run `action(session)` at most once per key, and give the same answer every time. Returns (answer, was_replayed).

    A phone loses its connection after sending "place order". Did it work? The app cannot know, so it sends the same
    request again with the same key. The primary key on (owner, key) guarantees that only one of them does the work.
    """
    fingerprint = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
    try:
        with db.begin() as s:
            row = IdempotencyKey(owner=owner, key=key, fingerprint=fingerprint)
            s.add(row)
            s.flush()  # a second request with the same key waits here, then fails
            row.response = action(s)
            return row.response, False
    except IntegrityError:
        with db.begin() as s:
            row = s.get(IdempotencyKey, (owner, key))
            if row is None:
                raise  # some other rule was broken, not our key
            if row.fingerprint != fingerprint:
                raise Problem(422, "idempotency_key_reused", "This key was already used for a different request.") from None
            return row.response, True


def place(session, person: Person, order_in: OrderIn) -> Order:
    customer = session.get(Customer, order_in.customer_id)
    if customer is None or not customer.is_active:
        raise Problem(422, "customer_unknown", f"There is no active customer {order_in.customer_id}.")

    wanted: dict[str, int] = {}
    for line in order_in.lines:  # the same item twice in one basket becomes one line
        wanted[line.sku] = wanted.get(line.sku, 0) + line.quantity
    products = {p.sku: p for p in session.scalars(select(Product).where(Product.sku.in_(wanted)))}
    unknown = [sku for sku in wanted if sku not in products or not products[sku].is_active]
    if unknown:
        raise Problem(422, "product_unknown", f"Not for sale: {', '.join(unknown)}.", skus=unknown)

    warehouse, missing = None, {}
    for candidate in [order_in.warehouse] if order_in.warehouse else _best_first(session, wanted):
        attempt = session.begin_nested()  # a savepoint: undo this warehouse, keep the rest of the transaction
        missing[candidate] = stock.reserve(session, candidate, wanted)
        if not missing[candidate]:
            attempt.commit()
            warehouse = candidate
            break
        attempt.rollback()
    if warehouse is None:
        obs.REFUSED.labels("out_of_stock").inc()
        raise Problem(409, "out_of_stock", "No single warehouse has everything in this order.", missing=missing)

    lines = [OrderLine(line_no=n, sku=sku, quantity=quantity, unit_price_paise=products[sku].unit_price_paise)
             for n, (sku, quantity) in enumerate(wanted.items(), start=1)]
    total = sum(domain.line_total(line.unit_price_paise, line.quantity, 0) for line in lines)
    order = Order(customer_id=customer.customer_id, payment_method=order_in.payment_method, warehouse=warehouse,
                  total_paise=total, lines=lines, status="placed", version=1)
    session.add(order)
    session.flush()  # gives us the order number
    emit(session, "order.placed", person.username, order.id, status="placed", total_paise=total, warehouse=warehouse,
         stock=[{"warehouse": warehouse, "sku": sku} for sku in wanted])
    obs.ORDERS.labels(warehouse).inc()
    return order


def _best_first(session, wanted: dict[str, int]) -> list[str]:
    """Try the warehouse with the most spare stock first."""
    spare = dict(session.execute(select(Stock.warehouse, func.min(Stock.on_hand - Stock.reserved))
                                 .where(Stock.sku.in_(wanted)).group_by(Stock.warehouse)).all())
    return sorted(spare, key=lambda w: -spare[w]) or list(stock.WAREHOUSES)


def get(session, order_id: int, lock: bool = False) -> Order:
    order = session.get(Order, order_id, options=[selectinload(Order.lines)], with_for_update=lock or None)
    if order is None:
        raise Problem(404, "order_not_found", f"There is no order {order_id}.")
    return order


def move(session, person: Person, order_id: int, to: str, expected_version: int | None, note: str | None) -> Order:
    order = get(session, order_id, lock=True)
    if expected_version is not None and expected_version != order.version:
        raise Problem(409, "order_changed", f"Order {order_id} was changed by someone else (now {order.status!r}). "
                                            "Reload it and decide again.", version=order.version, status=order.status)
    domain.check_move(order.status, order.payment_method, to, person.role)
    apply_move(session, person.username, order, to, note)
    return order


def apply_move(session, actor: str, order: Order, to: str, note: str | None = None) -> None:
    """Change the status and everything that must change together with it, in the caller's transaction."""
    items = {line.sku: line.quantity for line in order.lines}
    if to == "shipped":
        stock.ship(session, order.warehouse, items)
    elif to == "cancelled":
        stock.release(session, order.warehouse, items)
    elif to == "returned":
        stock.take_back(session, order.warehouse, items)
    elif to == "delivered" and order.payment_method == "cod":  # the courier took the cash at the door
        session.add(Payment(order_id=order.id, gateway_ref=f"cash_{order.id}", amount_paise=order.total_paise, status="captured"))
    before, order.status = order.status, to
    order.version += 1
    order.updated_at = utcnow()
    emit(session, f"order.{to}", actor, order.id, status=to, previous=before, warehouse=order.warehouse, note=note)
    if to == "cancelled":
        owed = paid_paise(session, order.id) - refunded_paise(session, order.id)
        if owed > 0:  # we hold the customer's money for goods they will not get
            request_refund(session, "system", order, owed, "Order cancelled", approved_by=None)


def paid_paise(session, order_id: int) -> int:
    return session.scalar(select(func.coalesce(func.sum(Payment.amount_paise), 0))
                          .where(Payment.order_id == order_id, Payment.status == "captured"))


def refunded_paise(session, order_id: int) -> int:
    """Pending refunds count too. Otherwise two quick clicks could promise the same money twice."""
    return session.scalar(select(func.coalesce(func.sum(Refund.amount_paise), 0))
                          .where(Refund.order_id == order_id, Refund.status != "failed"))


def request_refund(session, requested_by: str, order: Order, amount: int, reason: str, approved_by: str | None) -> Refund:
    left = paid_paise(session, order.id) - refunded_paise(session, order.id)
    if amount > left:
        raise Problem(409, "refund_too_large", f"At most {left} paise can still be refunded on order {order.id}.", refundable_paise=left)
    refund = Refund(order_id=order.id, amount_paise=amount, reason=reason, requested_by=requested_by, approved_by=approved_by)
    session.add(refund)
    session.flush()
    emit(session, "refund.requested", requested_by, order.id, refund_id=refund.id, amount_paise=amount, reason=reason, approved_by=approved_by)
    return refund


def search(session, status: str | None, warehouse: str | None, customer_id: int | None, cursor: str | None, limit: int):
    """Newest first. The cursor remembers where the last page ended, so page 1,000 is as fast as page 1."""
    # Let the database add up the items. Loading every line of every order just to count them made this 3 times slower.
    items = select(func.coalesce(func.sum(OrderLine.quantity), 0)).where(OrderLine.order_id == Order.id).scalar_subquery()
    query = select(Order, Customer.city, items).join(Customer, Customer.customer_id == Order.customer_id)
    if status:
        query = query.where(Order.status == status)
    if warehouse:
        query = query.where(Order.warehouse == warehouse)
    if customer_id:
        query = query.where(Order.customer_id == customer_id)
    if cursor:
        if not cursor.isdigit():
            raise Problem(422, "bad_cursor", "Use the next_cursor value from the previous page.")
        query = query.where(Order.id < int(cursor))
    rows = session.execute(query.order_by(Order.id.desc()).limit(limit + 1)).all()
    more = len(rows) > limit
    return rows[:limit], str(rows[limit - 1][0].id) if more else None
