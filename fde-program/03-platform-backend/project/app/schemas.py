"""What the API accepts and returns. Never return a database object directly: you will leak a column one day."""
from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Warehouse = Literal["BLR", "BHI", "GGN"]
PaymentMethod = Literal["upi", "card", "cod", "netbanking"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")  # a typo in a field name is an error, not something silently ignored


class LoginIn(Strict):
    username: str = Field(max_length=40)
    password: str = Field(max_length=200)


class TokenOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    username: str
    full_name: str
    role: str


class LineIn(Strict):
    sku: str = Field(max_length=40)
    quantity: int = Field(ge=1, le=100)


class OrderIn(Strict):  # no price here: the client never tells us what something costs
    customer_id: int
    payment_method: PaymentMethod
    warehouse: Warehouse | None = None
    lines: Annotated[list[LineIn], Field(min_length=1, max_length=50)]


class MoveIn(Strict):
    to: str = Field(max_length=12)
    expected_version: int | None = None
    note: str | None = Field(default=None, max_length=300)


class LineOut(BaseModel):
    line_no: int
    sku: str
    name: str
    quantity: int
    unit_price_paise: int
    discount_pct: int


class EventOut(BaseModel):
    id: int
    type: str
    order_id: int | None
    data: dict
    actor: str
    created_at: datetime


class OrderSummary(BaseModel):
    id: int
    status: str
    customer_id: int
    city: str
    warehouse: str
    payment_method: str
    total_paise: int
    item_count: int
    version: int
    created_at: datetime
    updated_at: datetime


class RefundOut(BaseModel):
    id: int
    order_id: int
    amount_paise: int
    reason: str
    status: str
    requested_by: str
    approved_by: str | None
    created_at: datetime


class OrderOut(OrderSummary):
    lines: list[LineOut]
    timeline: list[EventOut]
    refunds: list[RefundOut]
    paid_paise: int
    allowed_moves: list[str]


class OrderPage(BaseModel):
    items: list[OrderSummary]
    next_cursor: str | None


class PaymentOut(BaseModel):
    payment_id: int
    order_id: int
    gateway_ref: str
    amount_paise: int
    status: str


class RefundIn(Strict):
    amount_paise: int = Field(gt=0)
    reason: str = Field(min_length=3, max_length=300)
    approved_by: str | None = Field(default=None, max_length=40)


class StockOut(BaseModel):
    warehouse: str
    sku: str
    name: str
    on_hand: int
    reserved: int
    available: int
    reorder_level: int
    low: bool
    for_sale: bool


class AdjustIn(Strict):
    warehouse: Warehouse
    sku: str = Field(max_length=40)
    change: int = Field(ge=-10_000, le=10_000)
    reason: str = Field(min_length=3, max_length=200)
