"""Queue-based processing for long-running tasks."""

import queue
import threading
from typing import Any, Callable, Optional


class TaskQueue:
    def __init__(self, workers: int = 2):
        self._q: "queue.Queue[Optional[Callable[[], Any]]]" = queue.Queue()
        self.workers = workers
        self._threads: list[threading.Thread] = []
        self.results: list[Any] = []
        self._lock = threading.Lock()
        self._running = False

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        for _ in range(self.workers):
            t = threading.Thread(target=self._worker, daemon=True)
            t.start()
            self._threads.append(t)

    def _worker(self) -> None:
        while self._running:
            try:
                job = self._q.get(timeout=0.1)
            except queue.Empty:
                continue
            if job is None:
                break
            try:
                res = job()
            except Exception as e:  # noqa: BLE001
                res = {"error": str(e)}
            with self._lock:
                self.results.append(res)
            self._q.task_done()

    def submit(self, job: Callable[[], Any]) -> None:
        self._q.put(job)

    def join(self, timeout: Optional[float] = None) -> None:
        self._q.join()

    def stop(self) -> None:
        self._running = False
        for _ in self._threads:
            self._q.put(None)
        for t in self._threads:
            t.join(timeout=1)
        self._threads.clear()
