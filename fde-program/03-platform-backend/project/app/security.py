"""Passwords, login tokens, and roles."""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
from dataclasses import dataclass
from datetime import timedelta
from typing import Annotated

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .db import utcnow
from .errors import Problem


@dataclass(frozen=True)
class Person:
    username: str
    role: str


def hash_password(password: str) -> str:
    """scrypt is slow and memory-hungry on purpose: checking one guess is cheap, checking billions is not."""
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"{base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}"


def password_matches(password: str, stored: str) -> bool:
    salt, digest = (base64.b64decode(part) for part in stored.split("$"))
    return hmac.compare_digest(hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1), digest)


def make_token(person: Person, secret: str, minutes: int) -> str:
    now = utcnow()
    claims = {"sub": person.username, "role": person.role, "iat": now, "exp": now + timedelta(minutes=minutes), "iss": "meridian"}
    return jwt.encode(claims, secret, algorithm="HS256")


def read_token(token: str, secret: str) -> Person:
    try:  # naming the algorithm matters: otherwise the attacker's token gets to choose it
        claims = jwt.decode(token, secret, algorithms=["HS256"], issuer="meridian", options={"require": ["exp", "sub", "role"]})
    except jwt.ExpiredSignatureError:
        raise Problem(401, "token_expired", "Your session has ended. Please log in again.") from None
    except jwt.InvalidTokenError:
        raise Problem(401, "token_invalid", "This token is not valid.") from None
    return Person(claims["sub"], claims["role"])


bearer = HTTPBearer(auto_error=False)


def current_person(request: Request, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> Person:
    if credentials is None:
        raise Problem(401, "not_logged_in", "Send your token in the Authorization header: Bearer <token>.")
    person = read_token(credentials.credentials, request.app.state.settings.jwt_secret.get_secret_value())
    request.state.username = person.username  # picked up by the access log
    return person


Me = Annotated[Person, Depends(current_person)]


def allow(*roles: str):
    """Use as a dependency: `person: Annotated[Person, Depends(allow("manager"))]`."""
    def check(person: Me) -> Person:
        if person.role not in roles:
            raise Problem(403, "role_not_allowed", f"This needs one of these roles: {', '.join(roles)}.")
        return person
    return check
