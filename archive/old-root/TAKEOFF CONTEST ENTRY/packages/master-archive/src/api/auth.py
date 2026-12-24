"""Authentication helpers for the master archive REST API."""

import os
import secrets


def get_secret_key() -> bytes:
    secret = os.getenv("ARCHIVE_SECRET_KEY")
    if not secret:
        if os.getenv("OT_ENV") == "production" or os.getenv("OT_STRICT_AUTH") == "1":
            raise RuntimeError("ARCHIVE_SECRET_KEY environment variable not set")
        secret = secrets.token_hex(32)
    return secret.encode("utf-8")