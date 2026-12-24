"""Demo: test /upload with real PDF files in docs/."""

import os
import json
import glob
from pathlib import Path

import requests

BASE = os.getenv("OPENTAKEOFF_API", "http://localhost:8000")
ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def test_upload(pdf_path):
    with open(pdf_path, "rb") as f:
        r = requests.post(f"{BASE}/upload", files={"file": (os.path.basename(pdf_path), f, "application/pdf")}, timeout=120)
    r.raise_for_status()
    return r.json()


def main():
    pdfs = sorted(DOCS.glob("*.pdf"))
    print(f"Found {len(pdfs)} PDFs in {DOCS}")
    summary = []
    for p in pdfs:
        try:
            res = test_upload(p)
            print(f"OK  {p.name}: {res['page_count']} pages")
            summary.append({"file": p.name, "page_count": res["page_count"], "sheets": res["sheets"][:3]})
        except Exception as e:
            print(f"ERR {p.name}: {e}")
            summary.append({"file": p.name, "error": str(e)})
    out_path = OUT / "upload_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"Saved results to {out_path}")


if __name__ == "__main__":
    main()