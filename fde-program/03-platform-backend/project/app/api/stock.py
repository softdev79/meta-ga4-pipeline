from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select

from ..models import Product, RestockRequest, Stock
from ..schemas import AdjustIn, StockOut, Warehouse
from ..security import Me, Person, allow
from ..services import stock
from .deps import Db

router = APIRouter(prefix="/stock", tags=["stock"])


def view(row: Stock, product: Product) -> StockOut:
    return StockOut(warehouse=row.warehouse, sku=row.sku, name=product.name, on_hand=row.on_hand, reserved=row.reserved,
                    available=row.available, reorder_level=row.reorder_level, low=row.available <= row.reorder_level, for_sale=product.is_active)


@router.get("")
def list_stock(db: Db, _: Me, warehouse: Warehouse | None = None, low: bool = False, q: str | None = None,
               limit: Annotated[int, Query(ge=1, le=500)] = 100) -> list[StockOut]:
    with db.read() as s:
        return [view(row, product) for row, product in stock.search(s, warehouse, low, q, limit)]


@router.post("/adjust")
def adjust_stock(body: AdjustIn, db: Db, person: Annotated[Person, Depends(allow("ops", "manager"))]) -> StockOut:
    with db.begin() as s:
        row = stock.adjust(s, person, body.warehouse, body.sku, body.change, body.reason)
        return view(row, s.get(Product, body.sku))


@router.get("/restock-requests")
def restock_requests(db: Db, _: Me) -> list[dict]:
    with db.read() as s:
        rows = s.scalars(select(RestockRequest).where(RestockRequest.status == "open").order_by(RestockRequest.id.desc()).limit(100))
        return [{"id": r.id, "warehouse": r.warehouse, "sku": r.sku, "quantity": r.quantity, "created_at": r.created_at} for r in rows]
