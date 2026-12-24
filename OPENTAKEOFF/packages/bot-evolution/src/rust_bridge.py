"""Bridge to the Rust ability-composition catalog via ctypes."""

import ctypes
import json
import os
from pathlib import Path


def _lib_path() -> Path | None:
    env = os.getenv("ABILITY_COMPOSITION_LIB")
    if env and Path(env).exists():
        return Path(env)
    here = Path(__file__).resolve()
    candidates = []
    for up in range(2, 7):
        root = here.parents[up]
        for profile in ("debug", "release"):
            for name in ("ability_composition.dll", "libability_composition.so", "libability_composition.dylib"):
                candidates.append(root / "packages" / "ability-composition" / "target" / profile / name)
    # also relative to cwd
    cwd = Path.cwd()
    for profile in ("debug", "release"):
        for name in ("ability_composition.dll", "libability_composition.so", "libability_composition.dylib"):
            candidates.append(cwd / "packages" / "ability-composition" / "target" / profile / name)
            candidates.append(cwd / "target" / profile / name)
    for c in candidates:
        if c.exists():
            return c
    return None


class RustAbilityBridge:
    def __init__(self):
        self.lib = None
        self.available = False
        p = _lib_path()
        if p is None:
            return
        try:
            self.lib = ctypes.CDLL(str(p))
            self.lib.ac_version.restype = ctypes.c_char_p
            self.lib.ac_ability_names.restype = ctypes.c_char_p
            self.lib.ac_execute_ability.restype = ctypes.c_char_p
            self.lib.ac_free_string.argtypes = [ctypes.c_void_p]
            self.available = True
        except Exception:
            self.lib = None
            self.available = False

    def version(self) -> str:
        if not self.available:
            return "unavailable"
        raw = self.lib.ac_version()
        return raw.decode() if raw else ""

    def ability_names(self) -> list[str]:
        if not self.available:
            return []
        raw = self.lib.ac_ability_names()
        try:
            return json.loads(raw.decode()) if raw else []
        except Exception:
            return []

    def execute_ability(self, name: str, inputs: dict | None = None) -> dict:
        if not self.available:
            return {"error": "rust unavailable", "name": name}
        in_json = json.dumps(inputs or {})
        raw = self.lib.ac_execute_ability(name.encode(), in_json.encode())
        try:
            return json.loads(raw.decode()) if raw else {}
        except Exception:
            return {"raw": raw.decode() if raw else ""}

    def has_ability(self, name: str) -> bool:
        return name in self.ability_names()


# module-level singleton
_bridge = RustAbilityBridge()


def get_bridge() -> RustAbilityBridge:
    return _bridge


def rust_ability_names() -> list[str]:
    return _bridge.ability_names()


def rust_available() -> bool:
    return _bridge.available
