"""Master data worksheet forms for ACG algorithms.

A *master worksheet* is a reusable form template derived from an ACG algorithm entry.
One master database is produced per topic (folder) under
``packages/formula-memory/worksheets/``. Each construction project can clone the
master templates into its own worksheet database; instances cross-reference each
other and auto-fill as input/output operations are recorded.
"""

import json
import os
import sqlite3
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any, Dict, List, Optional


def _now() -> str:
    return datetime.utcnow().isoformat()


@dataclass
class WorksheetField:
    name: str
    label: str
    dtype: str = "text"          # text|number|bool|json
    required: bool = False
    default: Any = None
    source: str = ""             # io key that can auto-fill this field


@dataclass
class MasterWorksheetTemplate:
    worksheet_id: str
    acg_id: str
    topic: str
    form_name: str
    version: str = "1.0.0"
    fields: List[WorksheetField] = field(default_factory=list)
    cross_refs: List[str] = field(default_factory=list)   # other worksheet_ids
    auto_fill_rules: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["fields"] = [asdict(f) for f in self.fields]
        return d


# ---------------------------------------------------------------------------
# Master store (read-only view over per-topic DBs)
# ---------------------------------------------------------------------------
class MasterWorksheetStore:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir

    def list_topics(self) -> List[str]:
        out = []
        if not os.path.isdir(self.base_dir):
            return out
        for fn in os.listdir(self.base_dir):
            if fn.endswith(".db"):
                out.append(fn[:-3])
        return sorted(out)

    def _connect(self, topic: str) -> sqlite3.Connection:
        path = os.path.join(self.base_dir, topic + ".db")
        return sqlite3.connect(path)

    def list_worksheets(self, topic: str) -> List[Dict[str, Any]]:
        conn = self._connect(topic)
        try:
            rows = conn.execute(
                "SELECT worksheet_id, acg_id, form_name, version, fields, cross_refs, auto_fill_rules, metadata FROM worksheets"
            ).fetchall()
        finally:
            conn.close()
        out = []
        for r in rows:
            out.append({
                "worksheet_id": r[0],
                "acg_id": r[1],
                "form_name": r[2],
                "version": r[3],
                "fields": json.loads(r[4] or "[]"),
                "cross_refs": json.loads(r[5] or "[]"),
                "auto_fill_rules": json.loads(r[6] or "[]"),
                "metadata": json.loads(r[7] or "{}"),
            })
        return out

    def get_worksheet(self, topic: str, worksheet_id: str) -> Optional[Dict[str, Any]]:
        for w in self.list_worksheets(topic):
            if w["worksheet_id"] == worksheet_id:
                return w
        return None

    def all_worksheets(self) -> List[Dict[str, Any]]:
        out = []
        for t in self.list_topics():
            for w in self.list_worksheets(t):
                w = dict(w)
                w["_topic"] = t
                out.append(w)
        return out

    def cross_reference_graph(self) -> Dict[str, List[str]]:
        graph: Dict[str, List[str]] = {}
        for w in self.all_worksheets():
            graph[w["worksheet_id"]] = list(w.get("cross_refs", []))
        return graph


# ---------------------------------------------------------------------------
# Project worksheet database (per project)
# ---------------------------------------------------------------------------
class ProjectWorksheetDB:
    def __init__(self, db_path: str, project_id: str):
        self.db_path = db_path
        self.project_id = project_id
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS worksheet_instances (
                    instance_id TEXT PRIMARY KEY,
                    worksheet_id TEXT NOT NULL,
                    acg_id TEXT,
                    project_id TEXT NOT NULL,
                    values_json TEXT,
                    status TEXT DEFAULT 'draft',
                    created_at TEXT,
                    updated_at TEXT
                );
                CREATE TABLE IF NOT EXISTS io_events (
                    event_id TEXT PRIMARY KEY,
                    project_id TEXT NOT NULL,
                    operation TEXT NOT NULL,
                    payload_json TEXT,
                    created_at TEXT
                );
                CREATE TABLE IF NOT EXISTS auto_fill_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    instance_id TEXT,
                    field TEXT,
                    value TEXT,
                    source_event TEXT,
                    filled_at TEXT
                );
                CREATE TABLE IF NOT EXISTS cross_ref_links (
                    from_instance TEXT,
                    to_instance TEXT,
                    ref_type TEXT
                );
                CREATE TABLE IF NOT EXISTS masters (
                    worksheet_id TEXT PRIMARY KEY,
                    fields TEXT,
                    cross_refs TEXT,
                    auto_fill_rules TEXT
                );
                """
            )
            conn.commit()
        finally:
            conn.close()

    # -- instantiation -------------------------------------------------------
    def instantiate(self, master: Dict[str, Any]) -> str:
        iid = str(uuid.uuid4())
        values = {}
        for f in master.get("fields", []):
            if f.get("default") is not None:
                values[f["name"]] = f["default"]
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO worksheet_instances (instance_id, worksheet_id, acg_id, project_id, values_json, status, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
                (iid, master["worksheet_id"], master.get("acg_id"), self.project_id,
                 json.dumps(values), "draft", _now(), _now()),
            )
            conn.execute(
                "INSERT OR REPLACE INTO masters (worksheet_id, fields, cross_refs, auto_fill_rules) VALUES (?,?,?,?)",
                (master["worksheet_id"], json.dumps(master.get("fields", [])),
                 json.dumps(master.get("cross_refs", [])), json.dumps(master.get("auto_fill_rules", []))),
            )
            conn.commit()
        finally:
            conn.close()
        # cross-ref links
        for ref in master.get("cross_refs", []):
            self.add_cross_ref(iid, ref, "related")
        return iid

    def add_cross_ref(self, from_instance: str, to_worksheet_id: str, ref_type: str = "related") -> None:
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO cross_ref_links (from_instance, to_instance, ref_type) VALUES (?,?,?)",
                (from_instance, to_worksheet_id, ref_type),
            )
            conn.commit()
        finally:
            conn.close()

    # -- values -------------------------------------------------------------
    def get_instance(self, instance_id: str) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT instance_id, worksheet_id, acg_id, project_id, values_json, status, created_at, updated_at FROM worksheet_instances WHERE instance_id=?",
                (instance_id,),
            ).fetchone()
        finally:
            conn.close()
        if not row:
            return None
        return {
            "instance_id": row[0],
            "worksheet_id": row[1],
            "acg_id": row[2],
            "project_id": row[3],
            "values": json.loads(row[4] or "{}"),
            "status": row[5],
            "created_at": row[6],
            "updated_at": row[7],
        }

    def set_value(self, instance_id: str, field: str, value: Any) -> bool:
        inst = self.get_instance(instance_id)
        if not inst:
            return False
        vals = inst["values"]
        vals[field] = value
        conn = self._connect()
        try:
            cur = conn.execute(
                "UPDATE worksheet_instances SET values_json=?, updated_at=? WHERE instance_id=?",
                (json.dumps(vals), _now(), instance_id),
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()

    def list_instances(self) -> List[Dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT instance_id FROM worksheet_instances WHERE project_id=?", (self.project_id,)
            ).fetchall()
        finally:
            conn.close()
        return [self.get_instance(r[0]) for r in rows]

    # -- io + auto-fill -----------------------------------------------------
    def record_io(self, operation: str, payload: Dict[str, Any]) -> str:
        eid = str(uuid.uuid4())
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO io_events (event_id, project_id, operation, payload_json, created_at) VALUES (?,?,?,?,?)",
                (eid, self.project_id, operation, json.dumps(payload), _now()),
            )
            conn.commit()
        finally:
            conn.close()
        self._auto_fill(eid, operation, payload)
        return eid

    def _auto_fill(self, event_id: str, operation: str, payload: Dict[str, Any]) -> None:
        # For each instance, look up its master auto_fill_rules and apply matching.
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT instance_id, worksheet_id, values_json FROM worksheet_instances WHERE project_id=?",
                (self.project_id,),
            ).fetchall()
            master_rows = conn.execute(
                "SELECT worksheet_id, auto_fill_rules FROM masters"
            ).fetchall()
        finally:
            conn.close()
        masters = {wid: json.loads(rules or "[]") for wid, rules in master_rows}
        # build master-like dict
        master_map = {}
        for wid, rules in masters.items():
            master_map[wid] = {"auto_fill_rules": rules}
        for iid, wid, vj in rows:
            master = master_map.get(wid)
            if not master:
                continue
            vals = json.loads(vj or "{}")
            changed = False
            for rule in master.get("auto_fill_rules", []):
                # rule: {trigger: operation or '*', source: io key, target: field, transform: 'copy'|'sum'}
                trig = rule.get("trigger", "*")
                if trig not in ("*", operation):
                    continue
                src = rule.get("source")
                tgt = rule.get("target")
                if src in payload and tgt:
                    transform = rule.get("transform", "copy")
                    if transform == "copy":
                        vals[tgt] = payload[src]
                    elif transform == "append" and isinstance(vals.get(tgt), list):
                        vals[tgt].append(payload[src])
                    elif transform == "increment":
                        vals[tgt] = (vals.get(tgt) or 0) + payload.get(src, 0)
                    changed = True
                    # log
                    c = self._connect()
                    try:
                        c.execute(
                            "INSERT INTO auto_fill_log (instance_id, field, value, source_event, filled_at) VALUES (?,?,?,?,?)",
                            (iid, tgt, json.dumps(payload[src]), event_id, _now()),
                        )
                        c.commit()
                    finally:
                        c.close()
            if changed:
                c = self._connect()
                try:
                    c.execute(
                        "UPDATE worksheet_instances SET values_json=?, updated_at=? WHERE instance_id=?",
                        (json.dumps(vals), _now(), iid),
                    )
                    c.commit()
                finally:
                    c.close()

    def _load_master_index(self) -> Dict[str, Dict[str, Any]]:
        # Best-effort: read from base master dir if available via env
        base = os.getenv("OPENTAKEOFF_WORKSHEET_DIR")
        if not base or not os.path.isdir(base):
            return {}
        store = MasterWorksheetStore(base)
        idx = {}
        for w in store.all_worksheets():
            idx[w["worksheet_id"]] = w
        return idx

    # -- cross-ref value pull -----------------------------------------------
    def pull_cross_ref_values(self, instance_id: str) -> Dict[str, Any]:
        """Pull values from linked instances (best-effort by worksheet_id)."""
        inst = self.get_instance(instance_id)
        if not inst:
            return {}
        conn = self._connect()
        try:
            refs = conn.execute(
                "SELECT to_instance FROM cross_ref_links WHERE from_instance=?", (instance_id,)
            ).fetchall()
        finally:
            conn.close()
        out = {}
        for (to,) in refs:
            other = self.get_instance(to)
            if other:
                out[to] = other.get("values", {})
        return out


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------
def build_master_worksheets(acg_root: str, out_dir: str) -> Dict[str, int]:
    """Generate per-topic master worksheet DBs from ACG files. Returns counts."""
    os.makedirs(out_dir, exist_ok=True)
    # group files by topic folder
    topics: Dict[str, List[str]] = {}
    for root, _, files in os.walk(acg_root):
        for fn in files:
            if not fn.endswith(".acg.json"):
                continue
            topics.setdefault(os.path.basename(root), []).append(os.path.join(root, fn))
    # remove empty
    topics = {k: v for k, v in topics.items() if v}
    counts = {}
    for topic, files in topics.items():
        db_path = os.path.join(out_dir, topic + ".db")
        # reset
        if os.path.exists(db_path):
            os.remove(db_path)
        conn = sqlite3.connect(db_path)
        try:
            conn.executescript(
                """
                CREATE TABLE algorithms (
                    acg_id TEXT PRIMARY KEY,
                    topic TEXT,
                    name TEXT,
                    description TEXT,
                    equation TEXT,
                    role TEXT,
                    taxonomy TEXT,
                    location TEXT,
                    state TEXT,
                    jurisdiction TEXT,
                    related_abilities TEXT,
                    related_blocks TEXT,
                    related_artifacts TEXT,
                    conflicts TEXT,
                    limitations TEXT,
                    overlooked_use_cases TEXT,
                    learning_vector_space TEXT,
                    paper_lineage TEXT,
                    acg_version TEXT,
                    source_file TEXT
                );
                CREATE TABLE worksheets (
                    worksheet_id TEXT PRIMARY KEY,
                    acg_id TEXT,
                    form_name TEXT,
                    version TEXT,
                    fields TEXT,
                    cross_refs TEXT,
                    auto_fill_rules TEXT,
                    metadata TEXT,
                    FOREIGN KEY (acg_id) REFERENCES algorithms(acg_id)
                );
                CREATE TABLE cross_references (
                    from_id TEXT,
                    to_id TEXT,
                    ref_type TEXT
                );
                """
            )
            # collect metadata for cross-reference pass
            topic_meta = []
            for fp in sorted(files):
                try:
                    d = json.load(open(fp, encoding="utf-8"))
                except Exception:
                    continue
                acg_id = d.get("id") or os.path.basename(fp).replace(".acg.json", "")
                topic_val = topic
                name = d.get("context_compression_prompt") or acg_id
                desc = d.get("math_foundation") or d.get("context_compression_prompt") or ""
                equation = d.get("core_equation")
                role = d.get("computational_role") or ""
                taxonomy = d.get("taxonomy") or []
                location = d.get("location") or ""
                state = d.get("state") or ""
                jurisdiction = d.get("jurisdiction") or ""
                rel_ab = d.get("related_abilities") or []
                rel_bl = d.get("related_blocks") or []
                rel_ar = d.get("related_artifacts") or []
                conflicts = d.get("conflicts") or []
                limitations = d.get("limitations") or ""
                ouc = d.get("overlooked_use_cases") or []
                lvs = d.get("learning_vector_space") or ""
                pl = d.get("paper_lineage") or []
                ver = d.get("acg_version") or "1.0"
                conn.execute(
                    "INSERT OR REPLACE INTO algorithms VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (acg_id, topic_val, name, desc, equation, role, json.dumps(taxonomy),
                     location, state, jurisdiction, json.dumps(rel_ab), json.dumps(rel_bl),
                     json.dumps(rel_ar), json.dumps(conflicts), limitations, json.dumps(ouc),
                     lvs, json.dumps(pl), ver, os.path.relpath(fp, acg_root)),
                )
                # build worksheet template
                wid = "WS-" + acg_id
                fields = [
                    {"name": "input_x", "label": "Primary input", "dtype": "text", "required": False, "default": None, "source": "input"},
                    {"name": "computed_result", "label": "Computed result", "dtype": "text", "required": False, "default": None, "source": "output"},
                    {"name": "quantity", "label": "Quantity", "dtype": "number", "required": False, "default": 0.0, "source": "quantity"},
                    {"name": "unit", "label": "Unit", "dtype": "text", "required": False, "default": "", "source": ""},
                    {"name": "notes", "label": "Notes", "dtype": "text", "required": False, "default": "", "source": ""},
                ]
                # cross refs from related_artifacts (map to worksheet ids if same topic)
                cross_refs = ["WS-" + a for a in rel_ar if a != acg_id]
                topic_meta.append((acg_id, wid, list(rel_bl), list(rel_ab), list(cross_refs)))
                auto_fill_rules = [
                    {"trigger": "input", "source": "value", "target": "input_x", "transform": "copy"},
                    {"trigger": "output", "source": "result", "target": "computed_result", "transform": "copy"},
                    {"trigger": "quantity", "source": "qty", "target": "quantity", "transform": "copy"},
                ]
                metadata = {
                    "taxonomy": taxonomy,
                    "role": role,
                    "equation": equation,
                    "location": location,
                    "state": state,
                    "jurisdiction": jurisdiction,
                }
                conn.execute(
                    "INSERT OR REPLACE INTO worksheets VALUES (?,?,?,?,?,?,?,?)",
                    (wid, acg_id, acg_id + " worksheet", "1.0.0",
                     json.dumps(fields), json.dumps(cross_refs), json.dumps(auto_fill_rules),
                     json.dumps(metadata)),
                )
            # Second pass: add cross-references between worksheets sharing a related_block or related_ability.
            by_block: Dict[str, List[str]] = {}
            by_ability: Dict[str, List[str]] = {}
            for acg_id, wid, rbl, rab, _ in topic_meta:
                for b in rbl:
                    by_block.setdefault(b, []).append(wid)
                for a in rab:
                    by_ability.setdefault(a, []).append(wid)
            extra_refs: Dict[str, List[str]] = {m[1]: [] for m in topic_meta}
            for acg_id, wid, rbl, rab, _ in topic_meta:
                candidates = set()
                for b in rbl:
                    for other in by_block.get(b, []):
                        if other != wid:
                            candidates.add(other)
                for a in rab:
                    for other in by_ability.get(a, []):
                        if other != wid:
                            candidates.add(other)
                # cap to keep graph manageable
                extra_refs[wid] = sorted(candidates)[:8]
            # merge and persist
            for acg_id, wid, rbl, rab, base in topic_meta:
                merged = list(dict.fromkeys(base + extra_refs[wid]))
                conn.execute(
                    "UPDATE worksheets SET cross_refs=? WHERE worksheet_id=?",
                    (json.dumps(merged), wid),
                )
                for ref in merged:
                    conn.execute(
                        "INSERT INTO cross_references (from_id, to_id, ref_type) VALUES (?,?,?)",
                        (wid, ref, "related"),
                    )
            conn.commit()
        finally:
            conn.close()
        counts[topic] = len(files)
    return counts


def create_project_worksheet_db(project_id: str, template_dir: str, out_path: str) -> ProjectWorksheetDB:
    """Clone all master templates into a new per-project worksheet database.

    Cross-references declared by each master are resolved to concrete instance
    links after all instances have been created, so worksheets reference each
    other across topics.
    """
    pdb = ProjectWorksheetDB(out_path, project_id)
    store = MasterWorksheetStore(template_dir)
    masters = store.all_worksheets()
    instance_by_worksheet = {}
    for w in masters:
        iid = pdb.instantiate(w)
        instance_by_worksheet[w["worksheet_id"]] = iid
    # resolve cross-reference links across all instances
    for w in masters:
        src_iid = instance_by_worksheet[w["worksheet_id"]]
        for ref in w.get("cross_refs", []):
            tgt_iid = instance_by_worksheet.get(ref)
            if tgt_iid and tgt_iid != src_iid:
                pdb.add_cross_ref(src_iid, tgt_iid, "related")
    return pdb


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--acg-root", default="packages/formula-memory/formulas")
    ap.add_argument("--out-dir", default="packages/formula-memory/worksheets")
    args = ap.parse_args()
    c = build_master_worksheets(args.acg_root, args.out_dir)
    print("built", len(c), "topics,", sum(c.values()), "worksheets")
