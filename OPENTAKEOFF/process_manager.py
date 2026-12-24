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
        path = os.path.join(ROOT, "packages", name, "src")
        cmd = [sys.executable, "-m", "service"]
        env = dict(os.environ)
        env["PYTHONPATH"] = os.pathsep.join([ROOT, path, env.get("PYTHONPATH", "")])
        self.procs[name] = subprocess.Popen(cmd, cwd=path, env=env)

    def start_all(self) -> None:
        for name in PACKAGES:
            self.start(name)

    def stop(self, name: str) -> None:
        p = self.procs.pop(name, None)
        if p:
            p.terminate()
            try:
                p.wait(timeout=5)
            except Exception:
                p.kill()

    def stop_all(self) -> None:
        for name in list(self.procs):
            self.stop(name)

    def status(self) -> List[str]:
        alive = []
        for name, p in list(self.procs.items()):
            if p.poll() is None:
                alive.append(name)
            else:
                self.procs.pop(name, None)
        return alive