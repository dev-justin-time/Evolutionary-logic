"""Report process: list ACG files relevant to a project address and location compliance."""

import json
import os
from typing import List, Dict, Any


def _state_from_address(address: str) -> str:
    # naive: last token or 2-letter state code
    parts = address.replace(",", " ").split()
    for p in reversed(parts):
        if len(p) == 2 and p.isalpha():
            return p.upper()
    return ""


def scan_formulas(root: str) -> List[Dict[str, Any]]:
    results = []
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".acg.json"):
                continue
            path = os.path.join(dirpath, fn)
            try:
                with open(path) as f:
                    doc = json.load(f)
            except Exception:
                continue
            results.append({"path": path, "doc": doc})
    return results


def relevant_files(address: str, formulas_root: str) -> List[Dict[str, Any]]:
    state = _state_from_address(address)
    out = []
    for item in scan_formulas(formulas_root):
        doc = item["doc"]
        if state and (doc.get("state", "").upper() == state or state in doc.get("location", "").upper() or state in doc.get("jurisdiction", "").upper()):
            out.append(item)
    # if none, return all compliance files
    if not out:
        for item in scan_formulas(formulas_root):
            if "compliance" in item["path"].lower():
                out.append(item)
    return out


def generate_report(address: str, formulas_root: str) -> str:
    items = relevant_files(address, formulas_root)
    lines = [f"Location Compliance Report for: {address}", f"Relevant files: {len(items)}", ""]
    for it in items:
        doc = it["doc"]
        lines.append(f"- {os.path.relpath(it['path'], formulas_root)} :: {doc.get('id')} :: state={doc.get('state')} :: {doc.get('core_equation')}")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    addr = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Austin, TX"
    root = os.path.join(os.path.dirname(__file__), "..", "..", "..", "packages", "formula-memory", "formulas")
    root = os.path.abspath(root)
    print(generate_report(addr, root))
