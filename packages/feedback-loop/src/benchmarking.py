"""Performance benchmarking suite."""

import time
from typing import Any, Callable, Dict, List


class BenchmarkSuite:
    def __init__(self):
        self.results: List[Dict[str, Any]] = []

    def run(self, name: str, fn: Callable, *args, **kwargs) -> Dict[str, Any]:
        start = time.perf_counter()
        try:
            out = fn(*args, **kwargs)
            err = None
        except Exception as e:
            out = None
            err = str(e)
        elapsed = (time.perf_counter() - start) * 1000
        res = {"name": name, "elapsed_ms": elapsed, "result": out, "error": err}
        self.results.append(res)
        return res

    def regression_check(self, baseline_ms: float, tolerance: float = 0.1) -> bool:
        if not self.results:
            return True
        last = self.results[-1]["elapsed_ms"]
        return last <= baseline_ms * (1 + tolerance)

    def summary(self) -> str:
        return "\n".join(f"{r['name']}: {r['elapsed_ms']:.2}ms" for r in self.results)
