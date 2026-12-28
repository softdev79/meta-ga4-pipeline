"""Checks the login token that Module 3 gave to the user."""
from __future__ import annotations

import jwt

ROLES = {"ops", "support", "manager", "service"}


def read_token(token: str, secret: str) -> dict:
    """The dashboard sends the same token as to the backend. We check it again here: never trust "it comes from inside"."""
    claims = jwt.decode(token, secret, algorithms=["HS256"], issuer="meridian", options={"require": ["exp", "sub", "role"]})
    if claims["role"] not in ROLES:
        raise jwt.InvalidTokenError("unknown role")
    return claims
