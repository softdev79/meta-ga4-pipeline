from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Header, Request

from ..services import payments
from .deps import Db

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/webhook")
async def gateway_calls_us(request: Request, db: Db, x_meridian_signature: Annotated[str | None, Header()] = None) -> dict:
    """The payment gateway has no login. It proves who it is by signing the message with a secret we share."""
    body = await request.body()  # the exact bytes: parsing and re-writing the JSON would change them and break the signature
    payments.check_signature(request.app.state.settings.webhook_secret.get_secret_value(), body, x_meridian_signature)
    return {"result": await _in_thread(db, body)}


async def _in_thread(db, body: bytes) -> str:
    from anyio.to_thread import run_sync

    def work():
        with db.begin() as s:
            return payments.handle_webhook(s, body)
    return await run_sync(work)
