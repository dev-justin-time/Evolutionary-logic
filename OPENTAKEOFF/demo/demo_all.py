"""Run all demo scripts."""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
scripts = ["demo_upload_pdf.py", "demo_floorplan.py", "demo_storage.py", "demo_endpoints.py"]
for s in scripts:
    print(f"\n===== {s} =====")
    subprocess.run([sys.executable, str(HERE / s)], check=False)