"""Bridge to the Rust logic-blocks crate via its C ABI (lb_* functions)."""

import ctypes
import json
import os
from pathlib import Path


def _lib_path() -> Path | None:
    env = os.getenv("LOGIC_BLOCKS_LIB")
    if env and Path(env).exists():
        return Path(env)
    here = Path(__file__).resolve()
    candidates = []
    for up in range(2, 8):
        root = here.parents[up]
        for profile in ("debug", "release"):
            for name in ("logic_blocks.dll", "liblogic_blocks.so", "liblogic_blocks.dylib"):
                candidates.append(root / "packages" / "logic-blocks" / "target" / profile / "deps" / name)
                candidates.append(root / "packages" / "logic-blocks" / "target" / profile / name)
    cwd = Path.cwd()
    for profile in ("debug", "release"):
        for name in ("logic_blocks.dll", "liblogic_blocks.so", "liblogic_blocks.dylib"):
            candidates.append(cwd / "packages" / "logic-blocks" / "target" / profile / name)
            candidates.append(cwd / "target" / profile / name)
    for c in candidates:
        if c.exists():
            return c
    return None


class LogicBlocksBridge:
    def __init__(self):
        self.lib = None
        self.available = False
        p = _lib_path()
        if p is None:
            return
        try:
            self.lib = ctypes.CDLL(str(p))
            self.lib.lb_version.restype = ctypes.c_char_p
            self.lib.lb_block_names.restype = ctypes.c_char_p
            self.lib.lb_free_string.argtypes = [ctypes.c_void_p]
            self.lib.lb_add.argtypes = [ctypes.c_double, ctypes.c_double]
            self.lib.lb_add.restype = ctypes.c_double
            self.available = True
        except Exception:
            self.lib = None
            self.available = False

    def version(self) -> str:
        if not self.available:
            return "unavailable"
        raw = self.lib.lb_version()
        return raw.decode() if raw else ""

    def block_names(self) -> list[str]:
        if not self.available:
            return []
        raw = self.lib.lb_block_names()
        try:
            return json.loads(raw.decode()) if raw else []
        except Exception:
            return []

    def add(self, a: float, b: float) -> float:
        if not self.available:
            return a + b
        return self.lib.lb_add(a, b)

    def free(self, ptr):
        if self.available and ptr:
            self.lib.lb_free_string(ptr)


_bridge = LogicBlocksBridge()


def get_bridge() -> LogicBlocksBridge:
    return _bridge


def logic_blocks_available() -> bool:
    return _bridge.available


def logic_block_names() -> list[str]:
    return _bridge.block_names()