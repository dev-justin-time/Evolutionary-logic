"""Secret manager helper."""

import os
import json
from typing import Optional


class SecretManager:
    def __init__(self, vault_path: Optional[str] = None):
        self.vault_path = vault_path or os.getenv("SECRET_VAULT_PATH", "")
        self._cache: dict[str, str] = {}

    def get(self, key: str) -> Optional[str]:
        if key in self._cache:
            return self._cache[key]
        # env first
        val = os.getenv(key)
        if val:
            self._cache[key] = val
            return val
        # vault file
        if self.vault_path and os.path.exists(self.vault_path):
            try:
                with open(self.vault_path) as f:
                    data = json.load(f)
                if key in data:
                    self._cache[key] = data[key]
                    return data[key]
            except Exception:
                pass
        return None

    def rotate(self, key: str, new_value: str) -> None:
        self._cache[key] = new_value
        os.environ[key] = new_value
