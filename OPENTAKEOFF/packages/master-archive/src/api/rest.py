"""RESTful API endpoints (framework-agnostic handlers)."""

import base64
import hashlib
import hmac
import json
import os
import secrets
from typing import Any, Dict, List, Optional


class AuthMiddleware:
    """Lightweight HMAC-based token verification (no external deps)."""

    def __init__(self, secret: Optional[str] = None, roles: Optional[Dict[str, str]] = None):
        if secret is not None:
            resolved = secret
        else:
            try:
                from .auth import get_secret_key
                self.secret = get_secret_key()
                return
            except Exception:
                resolved = os.getenv("ARCHIVE_SECRET_KEY") or secrets.token_hex(32)
        self.secret = resolved.encode("utf-8")
        self.roles = roles or {}

    def _b64url(self, data: bytes) -> str:
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

    def issue(self, subject: str, role: str = "user", ttl_seconds: int = 1800) -> str:
        import time
        header = self._b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
        payload = self._b64url(json.dumps({"sub": subject, "role": role, "exp": int(time.time()) + ttl_seconds}).encode())
        sig = hmac.new(self.secret, f"{header}.{payload}".encode(), hashlib.sha256).digest()
        return f"{header}.{payload}.{self._b64url(sig)}"

    def rotate_secret(self) -> None:
        self.secret = secrets.token_bytes(32)

    def verify(self, token: str) -> Dict[str, Any]:
        try:
            header_b, payload_b, sig_b = token.split(".")
        except ValueError:
            raise PermissionError("malformed token")
        expected = hmac.new(self.secret, f"{header_b}.{payload_b}".encode(), hashlib.sha256).digest()
        actual = base64.urlsafe_b64decode(sig_b + "=" * (-len(sig_b) % 4))
        if not hmac.compare_digest(expected, actual):
            raise PermissionError("invalid signature")
        payload = json.loads(base64.urlsafe_b64decode(payload_b + "=" * (-len(payload_b) % 4)))
        import time
        if "exp" in payload and int(payload["exp"]) < int(time.time()):
            raise PermissionError("token expired")
        return payload

    def require(self, token: str, role: Optional[str] = None) -> Dict[str, Any]:
        payload = self.verify(token)
        if role and payload.get("role") != role and payload.get("role") != "admin":
            raise PermissionError("insufficient role")
        return payload


class RestAPI:
    def __init__(self, tracker, auth: Optional[AuthMiddleware] = None, rate_limit: int = 60):
        self.tracker = tracker
        self.auth = auth or AuthMiddleware()
        self.rate_limit = rate_limit
        self._rate_state: Dict[str, list] = {}

    def _rate_check(self, key: str) -> None:
        import time
        now = time.time()
        window = self._rate_state.setdefault(key, [])
        window[:] = [t for t in window if now - t < 60]
        if len(window) >= self.rate_limit:
            raise PermissionError("rate limit exceeded")
        window.append(now)

    def _check(self, token: Optional[str], role: Optional[str] = None) -> None:
        if token is None:
            raise PermissionError("authentication required")
        self._rate_check(token[:8])
        self.auth.require(token, role)

    def health(self) -> Dict[str, Any]:
        return {"status": "ok", "artifacts": len(self.tracker.list_all())}

    def list_artifacts(self, artifact_type: Optional[str] = None, limit: int = 50, offset: int = 0, token: Optional[str] = None) -> List[Dict[str, Any]]:
        self._check(token)
        arts = self.tracker.list_all()
        if artifact_type:
            arts = [a for a in arts if a.artifact_type == artifact_type]
        page = arts[offset:offset + limit]
        return [{"id": a.id, "name": a.name, "type": a.artifact_type, "rating": a.rating} for a in page]

    def get_artifact(self, artifact_id: str, token: Optional[str] = None) -> Optional[Dict[str, Any]]:
        self._check(token)
        a = self.tracker.get(artifact_id)
        if not a:
            return None
        return {"id": a.id, "name": a.name, "type": a.artifact_type, "rating": a.rating, "usage_count": a.usage_count}

    def create_artifact(self, payload: Dict[str, Any], token: Optional[str] = None) -> Dict[str, Any]:
        self._check(token, "admin")
        try:
            from ..models import Artifact
        except ImportError:
            from models import Artifact
        art = Artifact(id=payload["id"], artifact_type=payload["type"], name=payload["name"], creator=payload.get("creator", "unknown"))
        self.tracker.create(art)
        return {"id": art.id, "status": "created"}

    def delete_artifact(self, artifact_id: str, token: Optional[str] = None) -> Dict[str, Any]:
        self._check(token, "admin")
        ok = self.tracker.delete(artifact_id)
        return {"id": artifact_id, "deleted": ok}

    def export_model_card(self, artifact_id: str, token: Optional[str] = None) -> Dict[str, Any]:
        self._check(token)
        a = self.tracker.get(artifact_id)
        if not a:
            return {"error": "not found"}
        card = {
            "id": a.id,
            "name": a.name,
            "type": a.artifact_type,
            "rating": a.rating,
            "usage_count": a.usage_count,
            "creator": getattr(a, "creator", "unknown"),
            "performance": getattr(a, "performance", {}),
            "lineage": getattr(a, "lineage", []),
        }
        md = (
            f"# Model Card: {a.name}\n\n"
            f"- **ID**: {a.id}\n"
            f"- **Type**: {a.artifact_type}\n"
            f"- **Rating**: {a.rating}\n"
            f"- **Usage count**: {a.usage_count}\n"
            f"- **Creator**: {getattr(a, 'creator', 'unknown')}\n"
        )
        card["markdown"] = md
        return card
