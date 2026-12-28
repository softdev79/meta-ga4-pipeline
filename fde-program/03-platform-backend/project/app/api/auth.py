from __future__ import annotations

from fastapi import APIRouter, Request

from ..errors import Problem
from ..models import User
from ..schemas import LoginIn, TokenOut
from ..security import Me, Person, hash_password, make_token, password_matches
from .deps import Db

router = APIRouter(prefix="/auth", tags=["login"])
NOBODY = hash_password("no user has this password")


@router.post("/login")
def login(body: LoginIn, request: Request, db: Db) -> TokenOut:
    with db.read() as s:
        user = s.get(User, body.username.strip().lower())
    # Do the slow check even for unknown names. Otherwise a fast "no" tells an attacker which names exist.
    ok = password_matches(body.password, user.password_hash if user else NOBODY)
    if not (user and ok):
        raise Problem(401, "login_failed", "Wrong username or password.")
    settings = request.app.state.settings
    token = make_token(Person(user.username, user.role), settings.jwt_secret.get_secret_value(), settings.token_minutes)
    return TokenOut(access_token=token, username=user.username, full_name=user.full_name, role=user.role)


@router.get("/me")
def me(person: Me) -> dict:
    return {"username": person.username, "role": person.role}
