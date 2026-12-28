"""Small things that every router needs."""
from typing import Annotated

from fastapi import Depends, Request

from ..db import Database


def _db(request: Request) -> Database:
    return request.app.state.db


Db = Annotated[Database, Depends(_db)]
