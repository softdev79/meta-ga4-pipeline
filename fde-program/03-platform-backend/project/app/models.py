"""Database tables. Compare with core-schema/schema.sql from Module 1: same rules, written as Python classes."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, CheckConstraint, ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base, UtcDateTime, utcnow


class User(Base):
    __tablename__ = "users"
    username: Mapped[str] = mapped_column(String(40), primary_key=True)
    full_name: Mapped[str]
    role: Mapped[str]
    password_hash: Mapped[str]


class WrongLogin(Base):
    """How often somebody tried a wrong password for a name. Also for names that do not exist, otherwise the answer would tell which ones do."""
    __tablename__ = "wrong_logins"
    username: Mapped[str] = mapped_column(String(40), primary_key=True)
    tries: Mapped[int]
    last_at: Mapped[datetime] = mapped_column(UtcDateTime)


class Customer(Base):
    __tablename__ = "customers"  # no name, phone or full email: this service does not need them, so it does not hold them
    customer_id: Mapped[int] = mapped_column(primary_key=True)
    city: Mapped[str]
    email_masked: Mapped[str | None]
    is_active: Mapped[bool] = mapped_column(default=True)


class Product(Base):
    __tablename__ = "products"
    sku: Mapped[str] = mapped_column(String(40), primary_key=True)
    name: Mapped[str]
    category: Mapped[str]
    unit_price_paise: Mapped[int]
    is_active: Mapped[bool] = mapped_column(default=True)


class Stock(Base):
    __tablename__ = "stock"
    warehouse: Mapped[str] = mapped_column(String(3), primary_key=True)
    sku: Mapped[str] = mapped_column(ForeignKey("products.sku"), primary_key=True)
    on_hand: Mapped[int]
    reserved: Mapped[int] = mapped_column(default=0)
    reorder_level: Mapped[int] = mapped_column(default=20)
    __table_args__ = (CheckConstraint("on_hand >= 0"), CheckConstraint("reserved >= 0 AND reserved <= on_hand"))

    @property
    def available(self) -> int:
        return self.on_hand - self.reserved


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.customer_id"), index=True)
    status: Mapped[str] = mapped_column(String(12), default="placed")
    payment_method: Mapped[str] = mapped_column(String(12))
    total_paise: Mapped[int]
    warehouse: Mapped[str] = mapped_column(String(3))
    version: Mapped[int] = mapped_column(default=1)  # goes up on every change: see "optimistic locking" in the lesson
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utcnow)
    lines: Mapped[list[OrderLine]] = relationship(order_by="OrderLine.line_no", cascade="all, delete-orphan")
    __table_args__ = (Index("ix_orders_status_updated", "status", "updated_at"), Index("ix_orders_created", "created_at"))


class OrderLine(Base):
    __tablename__ = "order_lines"
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), primary_key=True)
    line_no: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(ForeignKey("products.sku"), index=True)
    quantity: Mapped[int]
    unit_price_paise: Mapped[int]  # the price on the day of sale
    discount_pct: Mapped[int] = mapped_column(default=0)
    product: Mapped[Product] = relationship(lazy="joined")
    __table_args__ = (CheckConstraint("quantity > 0"),)


class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), index=True)
    gateway_ref: Mapped[str] = mapped_column(String(40), unique=True)
    amount_paise: Mapped[int]
    status: Mapped[str] = mapped_column(String(12), default="created")  # created -> captured | failed
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utcnow)


class Refund(Base):
    __tablename__ = "refunds"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), index=True)
    amount_paise: Mapped[int]
    reason: Mapped[str]
    status: Mapped[str] = mapped_column(String(12), default="pending")  # pending -> processed | failed
    requested_by: Mapped[str]
    approved_by: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utcnow)
    __table_args__ = (CheckConstraint("amount_paise > 0"),)


class Event(Base):
    """The outbox. Written in the same transaction as the change it describes, sent to the outside world afterwards."""
    __tablename__ = "events"
    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String(40))
    order_id: Mapped[int | None] = mapped_column(index=True)
    data: Mapped[dict] = mapped_column(JSON, default=dict)
    actor: Mapped[str]
    request_id: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utcnow)
    published_at: Mapped[datetime | None] = mapped_column(UtcDateTime)
    __table_args__ = (Index("ix_events_waiting", "id", sqlite_where=text("published_at IS NULL"),
                            postgresql_where=text("published_at IS NULL")),)


class HandledEvent(Base):
    """Which consumer has already handled which event. This is what makes "delivered twice" harmless."""
    __tablename__ = "handled_events"
    consumer: Mapped[str] = mapped_column(String(40), primary_key=True)
    event_id: Mapped[str] = mapped_column(String(60), primary_key=True)
    handled_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utcnow)


class IdempotencyKey(Base):
    __tablename__ = "idempotency_keys"
    owner: Mapped[str] = mapped_column(String(40), primary_key=True)
    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    fingerprint: Mapped[str] = mapped_column(String(64))
    response: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utcnow)


class RestockRequest(Base):
    __tablename__ = "restock_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    warehouse: Mapped[str] = mapped_column(String(3))
    sku: Mapped[str] = mapped_column(ForeignKey("products.sku"))
    quantity: Mapped[int]
    status: Mapped[str] = mapped_column(String(10), default="open")
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, default=utcnow)
    __table_args__ = (Index("one_open_restock_per_item", "warehouse", "sku", unique=True,
                            sqlite_where=text("status = 'open'"), postgresql_where=text("status = 'open'")),)
