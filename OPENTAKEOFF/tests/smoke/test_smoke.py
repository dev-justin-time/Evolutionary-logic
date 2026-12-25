import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "packages", "formula-memory", "src"))
sys.path.insert(0, os.path.join(ROOT, "packages", "master-archive", "src"))


def test_version_file():
    assert os.path.exists(os.path.join(ROOT, "VERSION"))
    v = open(os.path.join(ROOT, "VERSION")).read().strip()
    assert v and "." in v


def test_acg_files_present():
    import glob
    files = glob.glob(os.path.join(ROOT, "packages", "formula-memory", "formulas", "*", "*.acg.json"))
    assert len(files) >= 5
    # at least one cited algorithm
    import json
    cited = 0
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        if d.get("paper_lineage"):
            cited += 1
    assert cited == len(files)


def test_worksheet_store():
    from worksheet import MasterWorksheetStore
    s = MasterWorksheetStore(os.path.join(ROOT, "packages", "formula-memory", "worksheets"))
    assert s.list_topics()
    assert s.all_worksheets()


def test_audit_exists():
    assert os.path.exists(os.path.join(ROOT, "docs", "root", "audit.md"))
