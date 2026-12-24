"""Standard benchmark suite for bots and abilities."""

from typing import Callable, Dict, List


class BenchmarkCase:
    def __init__(self, name: str, fn: Callable, inputs, expected=None):
        self.name = name
        self.fn = fn
        self.inputs = inputs
        self.expected = expected

    def run(self) -> Dict:
        import time
        start = time.time()
        try:
            out = self.fn(self.inputs)
            err = None
        except Exception as e:  # noqa: BLE001
            out = None
            err = str(e)
        elapsed = (time.time() - start) * 1000.0
        passed = err is None and (self.expected is None or out == self.expected)
        return {"name": self.name, "passed": passed, "elapsed_ms": elapsed, "error": err, "output": out}


class StandardSuite:
    def __init__(self):
        self.cases: List[BenchmarkCase] = []

    def add(self, case: BenchmarkCase) -> None:
        self.cases.append(case)

    def run_all(self) -> Dict:
        results = [c.run() for c in self.cases]
        passed = sum(1 for r in results if r["passed"])
        return {
            "total": len(results),
            "passed": passed,
            "failed": len(results) - passed,
            "results": results,
        }