"""Shared process manager for Python packages."""

import os
import subprocess
import sys
from typing import Dict, List

ROOT = os.path.dirname(os.path.abspath(__file__))
PACKAGES = ["bot-evolution", "swarm-coordination", "master-archive", "feedback-loop"]


class ProcessManager:
    def __init__(self):
        self.procs: Dict[str, subprocess.Popen] = {}

    def start(self, name: str) -> None:
        if name in self.procs:
            return
        path = os.path.join(ROOT, "packages", name)
        cmd = [sys.executable, "-c", "import time; time.sleep(3600)"]
        self.procs[name] = subprocess.Popen(cmd, cwd=path)

    def start_all(self) -> None:
        for name in PACKAGES:
            self.start(name)

    def stop(self, name: str) -> None:
        p = self.procs.pop(name, None)
        if p:
            p.terminate()

    def stop_all(self) -> None:
        for name in list(self.procs):
            self.stop(name)

    def status(self) -> List[str]:
        return list(self.procs.keys())
