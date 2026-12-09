"""登录与会话令牌（轻量 HMAC，无外部依赖）。"""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import time
from typing import Any

from cobsquay import db

SESSION_SECRET = os.environ.get("COBSQUAY_SESSION_SECRET", "cobsquay-dev-secret-change-me")
TOKEN_TTL_SEC = 8 * 3600


def hash_password(password: str, salt: bytes | None = None) -> str:
    if salt is None:
        salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return salt.hex() + ":" + dk.hex()


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, dk_hex = stored.split(":", 1)
        salt = bytes.fromhex(salt_hex)
        expect = bytes.fromhex(dk_hex)
        got = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
        return hmac.compare_digest(expect, got)
    except (ValueError, TypeError):
        return False


def find_user(username: str) -> dict[str, Any] | None:
    with db.transaction() as conn:
        row = conn.execute(
            "SELECT id, username, password_hash, display_name FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    if not row:
        return None
    return dict(row)


def authenticate(username: str, password: str) -> dict[str, Any] | None:
    user = find_user(username)
    if not user or not verify_password(password, user["password_hash"]):
        return None
    return {
        "id": user["id"],
        "username": user["username"],
        "display_name": user["display_name"],
        "token": issue_token(user["username"]),
    }


def issue_token(username: str) -> str:
    exp = int(time.time()) + TOKEN_TTL_SEC
    payload = f"{username}:{exp}"
    sig = hmac.new(SESSION_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}:{sig}"


def validate_token(token: str | None) -> dict[str, Any] | None:
    if not token:
        return None
    parts = token.split(":")
    if len(parts) != 3:
        return None
    username, exp_s, sig = parts
    try:
        exp = int(exp_s)
    except ValueError:
        return None
    if exp < int(time.time()):
        return None
    payload = f"{username}:{exp_s}"
    expect = hmac.new(SESSION_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expect, sig):
        return None
    user = find_user(username)
    if not user:
        return None
    return {"username": username, "display_name": user["display_name"]}