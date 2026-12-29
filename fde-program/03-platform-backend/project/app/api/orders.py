from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query, Response
from sqlalchemy import select

from .. import domain
from ..errors import Problem
from ..models import Customer, Event, Order, Refund, User
from ..schemas import (
    EventOut,
    LineOut,
    MoveIn,
    OrderIn,
    OrderOut,
    OrderPage,
    OrderSummary,
    PaymentOut,
    RefundIn,
    RefundOut,
    Warehouse,
)
from ..security import Me, Person, allow
from ..services import orders, payments
from .deps import Db

router = APIRouter(prefix="/orders", tags=["orders"])
Key = Annotated[str, Header(alias="Idempotency-Key", min_length=8, max_length=100,
                            description="A random id made by the caller. Repeat the request with the same id if you got no answer.")]


def summary(order: Order, city: str, item_count: int) -> dict:
    return {"id": order.id, "status": order.status, "customer_id": order.customer_id, "city": city, "warehouse": order.warehouse,
            "payment_method": order.payment_method, "total_paise": order.total_paise,
            "item_count": item_count, "version": order.version,
            "created_at": order.created_at, "updated_at": order.updated_at}


def full(session, order: Order, person: Person) -> OrderOut:
    city = session.get(Customer, order.customer_id).city
    events = session.scalars(select(Event).where(Event.order_id == order.id).order_by(Event.id)).all()
    refunds = session.scalars(select(Refund).where(Refund.order_id == order.id).order_by(Refund.id)).all()
    return OrderOut(
        **summary(order, city, sum(line.quantity for line in order.lines)), paid_paise=orders.paid_paise(session, order.id),
        allowed_moves=domain.moves_for(order.status, order.payment_method, person.role),
        lines=[LineOut(line_no=x.line_no, sku=x.sku, name=x.product.name, quantity=x.quantity,
                       unit_price_paise=x.unit_price_paise, discount_pct=x.discount_pct) for x in order.lines],
        timeline=[EventOut.model_validate(e, from_attributes=True) for e in events],
        refunds=[RefundOut.model_validate(r, from_attributes=True) for r in refunds])


@router.get("")
def list_orders(db: Db, person: Me, status: str | None = None, warehouse: Warehouse | None = None, customer_id: int | None = None,
                cursor: str | None = None, limit: Annotated[int, Query(ge=1, le=200)] = 50) -> OrderPage:
    with db.read() as s:
        rows, next_cursor = orders.search(s, status, warehouse, customer_id, cursor, limit)
        return OrderPage(items=[OrderSummary(**summary(*row)) for row in rows], next_cursor=next_cursor)


@router.post("", status_code=201)
def place_order(body: OrderIn, db: Db, key: Key, response: Response,
                person: Annotated[Person, Depends(allow("support", "manager", "service"))]) -> OrderOut:
    def action(session):
        order = orders.place(session, person, body)
        session.flush()
        return full(session, order, person).model_dump(mode="json")
    answer, replayed = orders.once(db, person.username, key, body.model_dump(), action)
    response.headers["Idempotent-Replay"] = str(replayed).lower()
    return OrderOut(**answer)


@router.get("/{order_id}")
def read_order(order_id: int, db: Db, person: Me) -> OrderOut:
    with db.read() as s:
        return full(s, orders.get(s, order_id), person)


@router.post("/{order_id}/status")
def move_order(order_id: int, body: MoveIn, db: Db, person: Me) -> OrderOut:
    with db.begin() as s:
        order = orders.move(s, person, order_id, body.to, body.expected_version, body.note)
        s.flush()
        return full(s, order, person)


@router.post("/{order_id}/payments", status_code=201)
def start_payment(order_id: int, db: Db, person: Annotated[Person, Depends(allow("support", "manager", "service"))]) -> PaymentOut:
    with db.begin() as s:
        payment = payments.start(s, orders.get(s, order_id, lock=True))
        return PaymentOut(payment_id=payment.id, order_id=order_id, gateway_ref=payment.gateway_ref,
                          amount_paise=payment.amount_paise, status=payment.status)


@router.post("/{order_id}/refunds", status_code=201)
def refund_order(order_id: int, body: RefundIn, db: Db, key: Key,
                 person: Annotated[Person, Depends(allow("manager", "service"))]) -> RefundOut:
    """A manager decides alone. A program ("service") must name the person who approved it."""
    def action(session):
        if person.role == "service":
            approver = session.get(User, body.approved_by or "")
            if approver is None or approver.role not in ("support", "manager"):
                raise Problem(403, "approval_missing", "A program cannot refund money unless a named person approved it.")
        order = orders.get(session, order_id, lock=True)
        refund = orders.request_refund(session, person.username, order, body.amount_paise, body.reason,
                                       body.approved_by or person.username)
        return RefundOut.model_validate(refund, from_attributes=True).model_dump(mode="json")
    answer, _ = orders.once(db, person.username, key, {"order_id": order_id, **body.model_dump()}, action)
    return RefundOut(**answer)
