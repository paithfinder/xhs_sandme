from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any


def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def hash_password_sha256(password: str) -> str:
    return f"sha256:{hashlib.sha256(password.encode('utf-8')).hexdigest()}"


def verify_password(plain_password: str, expected_password: str | None, expected_hash: str | None) -> bool:
    if expected_hash:
        if expected_hash.startswith("sha256:"):
            return hmac.compare_digest(hash_password_sha256(plain_password), expected_hash)
        if expected_hash.startswith("plain:"):
            return hmac.compare_digest(plain_password, expected_hash.split(":", 1)[1])
        return hmac.compare_digest(plain_password, expected_hash)

    if expected_password is None:
        return False
    return hmac.compare_digest(plain_password, expected_password)


def create_access_token(subject: str, secret: str, expires_minutes: int) -> str:
    now = int(time.time())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"sub": subject, "iat": now, "exp": now + expires_minutes * 60}

    encoded_header = _b64encode(json.dumps(header, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    encoded_payload = _b64encode(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    signature = hmac.new(secret.encode("utf-8"), f"{encoded_header}.{encoded_payload}".encode("utf-8"), hashlib.sha256).digest()
    encoded_signature = _b64encode(signature)
    return f"{encoded_header}.{encoded_payload}.{encoded_signature}"


def decode_access_token(token: str, secret: str) -> dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid token format")

    encoded_header, encoded_payload, encoded_signature = parts
    signature = hmac.new(secret.encode("utf-8"), f"{encoded_header}.{encoded_payload}".encode("utf-8"), hashlib.sha256).digest()
    if not hmac.compare_digest(_b64encode(signature), encoded_signature):
        raise ValueError("Invalid token signature")

    payload = json.loads(_b64decode(encoded_payload).decode("utf-8"))
    if int(payload.get("exp", 0)) < int(time.time()):
        raise ValueError("Token expired")
    return payload
