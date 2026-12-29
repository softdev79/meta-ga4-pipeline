from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Request
from sqlalchemy import delete, or_, update
from sqlalchemy.exc import IntegrityError

from ..db import Database, utcnow
from ..errors import Problem
from ..models import User, WrongLogin
from ..schemas import LoginIn, TokenOut
from ..security import Me, Person, hash_password, make_token, password_matches
from .deps import Db

router = APIRouter(prefix="/auth", tags=["login"])
NOBODY = hash_password("no user has this password")
FREE_TRIES, PAUSE = 5, timedelta(seconds=30)      # five typing mistakes are human. After that: one try every 30 seconds
FORGET = timedelta(hours=1)


def take_a_try(db: Database, name: str) -> int:
    """Count first, look at the password afterwards. The other way round, a hundred guesses at the same moment would all get through.
    Returns 0, or how many seconds this name has to wait."""
    now = utcnow()
    try:
        with db.begin() as s:
            s.execute(delete(WrongLogin).where(WrongLogin.last_at < now - FORGET))
            may = or_(WrongLogin.tries < FREE_TRIES, WrongLogin.last_at < now - PAUSE)
            if s.execute(update(WrongLogin).where(WrongLogin.username == name, may).values(tries=WrongLogin.tries + 1, last_at=now)).rowcount:
                return 0
            wrong = s.get(WrongLogin, name)
            if wrong:
                return max(1, round((wrong.last_at + PAUSE - now).total_seconds()))
            s.add(WrongLogin(username=name, tries=1, last_at=now))
    except IntegrityError:                         # somebody else was the first with this name in the same millisecond
        pass
    return 0


@router.post("/login")
def login(body: LoginIn, request: Request, db: Db) -> TokenOut:
    name = body.username.strip().lower()
    if wait := take_a_try(db, name):
        raise Problem(429, "too_many_tries", f"Too many wrong passwords. Try again in {wait} seconds.", retry_after=wait)
    with db.read() as s:
        user = s.get(User, name)
    # Do the slow check even for unknown names. Otherwise a fast "no" tells an attacker which names exist.
    ok = password_matches(body.password, user.password_hash if user else NOBODY)
    if not (user and ok):
        raise Problem(401, "login_failed", "Wrong username or password.")
    with db.begin() as s:
        s.execute(delete(WrongLogin).where(WrongLogin.username == name))
    settings = request.app.state.settings
    token = make_token(Person(user.username, user.role), settings.jwt_secret.get_secret_value(), settings.token_minutes)
    return TokenOut(access_token=token, username=user.username, full_name=user.full_name, role=user.role)


@router.get("/me")
def me(person: Me) -> dict:
    return {"username": person.username, "role": person.role}
