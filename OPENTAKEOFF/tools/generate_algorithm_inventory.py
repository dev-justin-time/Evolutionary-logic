"""Generate the algorithm inventory report and master worksheet databases.

Usage:
    python tools/generate_algorithm_inventory.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACG_ROOT = os.path.join(ROOT, "packages", "formula-memory", "formulas")
WORKSHEET_DIR = os.path.join(ROOT, "packages", "formula-memory", "worksheets")
AUDIT_PATH = os.path.join(ROOT, "docs", "root", "audit.md")

# make master-archive importable
sys.path.insert(0, os.path.join(ROOT, "packages", "master-archive", "src"))
from worksheet import build_master_worksheets  # noqa: E402


def collect():
    records = []
    for root, _, files in os.walk(ACG_ROOT):
        topic = os.path.basename(root)
        if topic in ("", "formulas"):
            continue
        for fn in sorted(files):
            if not fn.endswith(".acg.json"):
                continue
            path = os.path.join(root, fn)
            try:
                d = json.load(open(path, encoding="utf-8"))
            except Exception:
                continue
            records.append((topic, fn, path, d))
    return records


def is_real_seed(d):
    prompt = d.get("context_compression_prompt") or ""
    eq = d.get("core_equation")
    # Only entries with a long descriptive prompt or no equation are hand-written seeds.
    return (len(prompt) > 100) or (eq is None)


def main():
    records = collect()
    total = len(records)
    topics = sorted({r[0] for r in records})
    seeds = [r for r in records if is_real_seed(r[3])]
    templated = total - len(seeds)

    # Build per-topic DBs
    counts = build_master_worksheets(ACG_ROOT, WORKSHEET_DIR)

    # Build audit section
    lines = []
    lines.append("")
    lines.append("## 9. Algorithm Inventory and Verification")
    lines.append("")
    lines.append("### 9.1 Verification Summary")
    lines.append("")
    lines.append(f"- Total ACG entries scanned: {total}")
    lines.append(f"- Topic folders: {len(topics)}")
    lines.append(f"- Hand-written (descriptive) seed algorithms: {len(seeds)}")
    lines.append(f"- Templated scaffold entries: {templated}")
    lines.append("")
    lines.append("Verification result: the ACG entries are NOT confirmed as real, named, "
                 "best-current-version algorithms. Only the following seed entries contain "
                 "descriptive algorithm content:")
    for topic, fn, path, d in seeds:
        lines.append(f"  - `{d.get('id')}` ({topic}) — {(d.get('context_compression_prompt') or '')[:120]}")
    lines.append("")
    lines.append("The remaining entries are auto-generated scaffolds (generic prompts such as "
                 "\"X algorithm N: high-value Y computation\", equation \"y = f(x)\", role "
                 "\"CoreSolver\"). They are placeholders, not real algorithms and not best-current "
                 "versions. The only real executable algorithms in the repository are the 12 atomic "
                 "formulas in `packages/formula-memory/src/atomic.rs` (shoelace_area, abs_value, "
                 "perimeter, wall_area, zscore_anomaly, cosine_similarity, shannon_entropy, "
                 "hmac_sha256, exponential_moving_avg, jaccard_similarity, topological_void_count, "
                 "reaction_diffusion_step).")
    lines.append("")
    lines.append("Recommendation: replace scaffold entries with real, cited algorithms (with "
                 "paper_lineage) or mark them clearly as scaffolds. Until then, treat them as "
                 "templates only.")
    lines.append("")
    lines.append("### 9.2 Topic Summary")
    lines.append("")
    lines.append("| Topic | Count | Master DB |")
    lines.append("|-------|-------|-----------|")
    for t in topics:
        c = counts.get(t, 0)
        lines.append(f"| {t} | {c} | `worksheets/{t}.db` |")
    lines.append("")
    lines.append("### 9.3 Algorithm Listing (one per line, in topic/filename order)")
    lines.append("")
    lines.append("Format: `ID` — description (role; equation; location/state/jurisdiction).")
    lines.append("")
    for topic, fn, path, d in records:
        aid = d.get("id") or fn.replace(".acg.json", "")
        prompt = (d.get("context_compression_prompt") or "").replace("\n", " ").strip()
        role = d.get("computational_role") or ""
        eq = d.get("core_equation")
        eq = "" if eq is None else str(eq)
        loc = d.get("location") or ""
        st = d.get("state") or ""
        jur = d.get("jurisdiction") or ""
        locstr = ", ".join(x for x in (loc, st, jur) if x)
        desc = prompt if prompt else (d.get("math_foundation") or "")
        extra = "; ".join(x for x in (role, eq, locstr) if x)
        if extra:
            lines.append(f"- `{aid}` ({topic}) — {desc} ({extra})")
        else:
            lines.append(f"- `{aid}` ({topic}) — {desc}")
    lines.append("")
    lines.append("### 9.4 Master Data Worksheets")
    lines.append("")
    lines.append(f"Generated {sum(counts.values())} master worksheet forms across "
                 f"{len(counts)} topic databases under `packages/formula-memory/worksheets/`.")
    lines.append("Each worksheet cross-references related worksheets (via `related_artifacts`) "
                 "and declares auto-fill rules for input/output/quantity/location operations.")
    lines.append("Template: `docs/algorithm_worksheet_template.json`.")
    lines.append("")
    lines.append("### 9.5 Project Worksheet Databases")
    lines.append("")
    lines.append("Each project creates its own worksheet database by cloning master templates:")
    lines.append("`ProjectWorksheetDB(db_path, project_id)` from "
                 "`packages/master-archive/src/worksheet.py`, then `instantiate(master)` per "
                 "worksheet and `record_io(operation, payload)` to trigger auto-fill.")
    lines.append("Cross-reference values can be pulled between instances via "
                 "`pull_cross_ref_values(instance_id)`.")
    lines.append("")

    section = "\n".join(lines)

    # Insert/replace between markers in audit.md
    START = "<!-- ALGO-INVENTORY-START -->"
    END = "<!-- ALGO-INVENTORY-END -->"
    block = f"{START}\n{section}\n{END}"
    text = open(AUDIT_PATH, encoding="utf-8").read()
    if START in text and END in text:
        import re
        text = re.sub(re.escape(START) + ".*?" + re.escape(END), block, text, count=1, flags=re.DOTALL)
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    with open(AUDIT_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print("updated audit.md; topics:", len(topics), "records:", total)


if __name__ == "__main__":
    main()
