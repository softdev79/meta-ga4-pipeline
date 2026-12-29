"""A small client for the scripts below: logs in, adds the token, and shows errors in plain words."""
from __future__ import annotations

import os
import uuid

import httpx2


class Meridian:
    def __init__(self, user: str = "priya", base_url: str | None = None, password: str | None = None, http=None):
        self.http = http or httpx2.Client(base_url=base_url or os.getenv("MERIDIAN_URL", "http://127.0.0.1:8000"), timeout=10)
        answer = self.http.post("/api/auth/login", json={"username": user, "password": password or os.getenv("MERIDIAN_DEMO_PASSWORD", "meridian-demo")})
        if answer.status_code != 200:
            raise SystemExit(f"Login as {user} failed: {answer.text}")
        self.headers = {"Authorization": f"Bearer {answer.json()['access_token']}"}

    def get(self, path: str, **params) -> dict | list:
        return self._check(self.http.get("/api" + path, params=params, headers=self.headers))

    def post(self, path: str, body: dict | None = None, key: str | None = None) -> dict:
        headers = self.headers | {"Idempotency-Key": key or str(uuid.uuid4())}
        return self._check(self.http.post("/api" + path, json=body, headers=headers))

    @staticmethod
    def _check(answer):
        if answer.status_code >= 400:
            problem = answer.json()
            raise RuntimeError(f"{answer.status_code} {problem.get('code', '')}: {problem.get('detail', problem)}")
        return answer.json()
