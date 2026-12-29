"""Checks the login token that Module 3 gave to the user."""
from __future__ import annotations

from dataclasses import dataclass

import jwt


@dataclass(frozen=True)
class Person:
    name: str
    role: str  # ops | support | manager | service
    token: str = ""


def read_token(token: str, secret: str) -> Person:
    claims = jwt.decode(token, secret, algorithms=["HS256"], issuer="meridian", options={"require": ["exp", "sub", "role"]})
    return Person(claims["sub"], claims["role"], token)
