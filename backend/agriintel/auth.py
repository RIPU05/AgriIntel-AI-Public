"""Minimal in-process operator sessions, isolated from research persistence."""

from __future__ import annotations

import hashlib
import os
import secrets
import threading
import time

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import HTTPException, Request
from pydantic import BaseModel, Field

COOKIE = "agriintel_session"
TTL_SECONDS = 30 * 60
WINDOW_SECONDS = 15 * 60
MAX_FAILURES = 5


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=200)
    password: str = Field(min_length=1, max_length=500)


class OperatorAuth:
    def __init__(self):
        self.operator = os.getenv("AGRIINTEL_OPERATOR_ID", "").strip()
        self.password_hash = os.getenv("AGRIINTEL_OPERATOR_PASSWORD_HASH", "")
        self.secure_cookie = os.getenv("AGRIINTEL_COOKIE_SECURE", "0") == "1"
        self.hasher = PasswordHasher()
        self.sessions: dict[str, tuple[str, str, float]] = {}
        self.failures: dict[str, tuple[int, float]] = {}
        self.lock = threading.Lock()

    @staticmethod
    def _digest(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    def login(self, username: str, password: str, address: str) -> tuple[str, str]:
        if not self.operator or not self.password_hash:
            raise HTTPException(503, "Operator authentication is not configured")
        key = address or "unknown"
        now = time.monotonic()
        with self.lock:
            failures, started = self.failures.get(key, (0, now))
            if now - started >= WINDOW_SECONDS:
                failures, started = 0, now
            if failures >= MAX_FAILURES:
                raise HTTPException(429, "Authentication temporarily unavailable")
        valid = False
        try:
            valid_hash = self.hasher.verify(self.password_hash, password)
            valid = valid_hash and secrets.compare_digest(username, self.operator)
        except (VerificationError, ValueError):
            pass
        if not valid:
            with self.lock:
                self.failures[key] = (failures + 1, started)
            raise HTTPException(401, "Invalid credentials")
        token, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        with self.lock:
            self.failures.pop(key, None)
            self.sessions = {digest: item for digest, item in self.sessions.items() if item[2] > now}
            if len(self.sessions) >= 64:
                oldest = min(self.sessions, key=lambda digest: self.sessions[digest][2])
                del self.sessions[oldest]
            self.sessions[self._digest(token)] = (self.operator, csrf, now + TTL_SECONDS)
        return token, csrf

    def require(self, request: Request, *, csrf: bool = False) -> tuple[str, str]:
        token = request.cookies.get(COOKIE, "")
        if not token:
            raise HTTPException(401, "Operator authentication required")
        digest = self._digest(token)
        now = time.monotonic()
        with self.lock:
            session = self.sessions.get(digest)
            if session and session[2] <= now:
                del self.sessions[digest]
                session = None
        if not session:
            raise HTTPException(401, "Operator authentication required")
        if csrf and not secrets.compare_digest(request.headers.get("x-csrf-token", ""), session[1]):
            raise HTTPException(403, "Request verification failed")
        return session[0], session[1]

    def logout(self, request: Request) -> None:
        token = request.cookies.get(COOKIE, "")
        with self.lock:
            self.sessions.pop(self._digest(token), None)
