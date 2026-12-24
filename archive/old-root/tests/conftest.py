import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKAGES = os.path.join(ROOT, "packages")
order = ["bot-evolution", "feedback-loop", "master-archive", "swarm-coordination"]
sys.path[:] = [p for p in sys.path if PACKAGES not in p]
for name in reversed(order):
    src = os.path.join(PACKAGES, name, "src")
    if os.path.isdir(src):
        sys.path.insert(0, src)
TESTS_DIR = os.path.join(ROOT, "tests")
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
