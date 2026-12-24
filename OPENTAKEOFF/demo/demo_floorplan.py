"""Demo: render PDF pages to images and test /floorplan/analyze."""

import os
import json
from pathlib import Path

import fitz  # PyMuPDF
import requests

BASE = os.getenv("OPENTAKEOFF_API", "http://localhost:8000")
ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def render_page(pdf_path, page_index=0, dpi=150):
    doc = fitz.open(str(pdf_path))
    page = doc[page_index]
    mat = fitz.Matrix(dpi / 72, dpi / 72)
    pix = page.get_pixmap(matrix=mat)
    img_bytes = pix.tobytes("png")
    doc.close()
    return img_bytes


def analyze_image(img_bytes, filename="page.png"):
    r = requests.post(f"{BASE}/floorplan/analyze", files={"file": (filename, img_bytes, "image/png")}, timeout=120)
    r.raise_for_status()
    return r.json()


def main():
    targets = [
        "Blueprints - Carriage House 1.pdf",
        "Blueprints - Carriage House 2.pdf",
        "Southern Farmhouse - Drawing Set - Jay Osborne 2023-02-01.pdf",
    ]
    results = []
    for name in targets:
        p = DOCS / name
        if not p.exists():
            print(f"MISSING {name}")
            continue
        doc = fitz.open(str(p))
        n = doc.page_count
        doc.close()
        # try first few pages
        for pi in range(min(3, n)):
            try:
                img = render_page(p, pi)
                (OUT / f"{Path(name).stem}_p{pi+1}.png").write_bytes(img)
                res = analyze_image(img, f"{Path(name).stem}_p{pi+1}.png")
                print(f"OK  {name} p{pi+1}: rooms={res['room_count']} method={res['detection_method']} size={res['image_size']}")
                results.append({"file": name, "page": pi + 1, "room_count": res["room_count"],
                                "detection_method": res["detection_method"], "image_size": res["image_size"]})
            except Exception as e:
                print(f"ERR {name} p{pi+1}: {e}")
                results.append({"file": name, "page": pi + 1, "error": str(e)})
    with open(OUT / "floorplan_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Saved to {OUT / 'floorplan_results.json'}")


if __name__ == "__main__":
    main()