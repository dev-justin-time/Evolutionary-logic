import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGES = ROOT / "packages"
for name in ["bot-evolution", "feedback-loop", "master-archive"]:
    src = PACKAGES / name / "src"
    if src.is_dir() and str(src) not in sys.path:
        sys.path.insert(0, str(src))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, HTTPException, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
import time
import collections
import uuid
import fitz
import csv
import logging
import json as _json

try:
    from models import PersistentArchive
    from api.rest import RestAPI, AuthMiddleware
except Exception:
    from master_archive.models import PersistentArchive  # type: ignore
    from master_archive.api.rest import RestAPI, AuthMiddleware  # type: ignore

try:
    import billing
    import smart_contract
    import license as lic
    import worksheet
except Exception:
    billing = None
    smart_contract = None
    lic = None
    worksheet = None

try:
    from monitoring import Monitor
except Exception:
    Monitor = None

try:
    import floorplan_inference
except Exception:
    try:
        from tools import floorplan_inference  # type: ignore
    except Exception:
        floorplan_inference = None

# Structured logging (via shared logging_config when available).
try:
    from logging_config import get_logger as _get_logger
    logger = _get_logger("opentakeoff")
except Exception:
    logging.basicConfig(level=os.getenv("OT_LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s %(message)s")
    logger = logging.getLogger("opentakeoff")

# Retry/backoff helper for model and external calls.
def retry_call(fn, *args, retries: int = 3, base_delay: float = 0.25, **kwargs):
    """Call fn(*args, **kwargs) with exponential backoff (sync)."""
    last = None
    for attempt in range(retries):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            last = e
            if attempt < retries - 1:
                time.sleep(base_delay * (2 ** attempt))
    raise last


# CORS allowlist from env (comma-separated). Defaults to local dev origins.
_cors_raw = os.getenv("OT_CORS_ORIGINS", "http://localhost:3000,http://localhost:5173,http://localhost:8000,http://127.0.0.1:5173,http://127.0.0.1:8080")
_cors_origins = [o.strip() for o in _cors_raw.split(",") if o.strip()]

# Fail fast in production if required env vars are missing.
_STRICT = os.getenv("OT_ENV", "").lower() in ("production", "prod") or os.getenv("OT_STRICT_AUTH", "").lower() in ("1", "true", "yes")
if _STRICT:
    if not os.getenv("ARCHIVE_SECRET_KEY"):
        raise RuntimeError("ARCHIVE_SECRET_KEY must be set in production")
    if not os.getenv("OT_CORS_ORIGINS"):
        raise RuntimeError("OT_CORS_ORIGINS must be set in production")
    logger.info("production mode: env checks passed")

app = FastAPI(title="OpenTakeoff Pro API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
)

# Simple in-memory rate limiter: per-IP request counts per window.
_RATE_LIMIT = int(os.getenv("OT_RATE_LIMIT", "60"))  # requests per window
_RATE_WINDOW = int(os.getenv("OT_RATE_WINDOW", "60"))  # seconds
_rate_buckets = collections.defaultdict(lambda: collections.deque())

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client = request.client.host if request.client else "unknown"
    now = time.time()
    bucket = _rate_buckets[client]
    while bucket and now - bucket[0] > _RATE_WINDOW:
        bucket.popleft()
    if len(bucket) >= _RATE_LIMIT:
        return JSONResponse(status_code=429, content={"detail": "rate limit exceeded"})
    bucket.append(now)
    return await call_next(request)

MAX_UPLOAD_BYTES = int(os.getenv("OT_MAX_UPLOAD_BYTES", str(25 * 1024 * 1024)))
ALLOWED_UPLOAD_CT = {"application/pdf", "image/png", "image/jpeg", "image/jpg", "application/octet-stream"}

def _validate_upload(file: UploadFile, data: bytes):
    if file.filename and (".." in file.filename or "/" in file.filename or "\\" in file.filename):
        raise HTTPException(status_code=400, detail="invalid filename")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="file too large")
    ct = (file.content_type or "").lower()
    if ct and ct not in ALLOWED_UPLOAD_CT:
        raise HTTPException(status_code=415, detail="unsupported content type")

tracker_store = {}


class ArtifactIn(BaseModel):
    id: str
    type: str
    name: str
    creator: str = "unknown"


_METRICS = collections.defaultdict(int)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    _METRICS["requests_total"] += 1
    _METRICS[f"path:{request.url.path}"] += 1
    resp = await call_next(request)
    _METRICS[f"status:{resp.status_code}"] += 1
    return resp


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    rid = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = rid
    response = await call_next(request)
    response.headers["X-Request-ID"] = rid
    try:
        logger.info("request %s %s -> %s", rid, request.url.path, response.status_code)
    except Exception:
        pass
    return response

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return {"metrics": dict(_METRICS)}


@app.get("/state/snapshot")
def state_snapshot():
    """Centralized state engine snapshot across all stores."""
    import sqlite3, os
    snap = {"stores": {}}
    for name, path in [        ("archive", os.getenv("ARCHIVE_DB_PATH", "data/archive.db")),
                        ("bot_evolution", os.getenv("OPENTAKEOFF_DB_PATH", "data/opentakeoff.db")),
                        ("swarm", "data/swarm.db"),
                        ("feedback", "data/feedback.db"),
                        ("smart_contracts", "data/smart_contracts.db")]:
        try:
            if not os.path.exists(path):
                snap["stores"][name] = {"exists": False}
                continue
            conn = sqlite3.connect(path)
            tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            counts = {}
            for t in tables:
                try:
                    counts[t] = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                except Exception:
                    counts[t] = None
            conn.close()
            snap["stores"][name] = {"exists": True, "tables": counts}
        except Exception as e:
            snap["stores"][name] = {"error": str(e)}
    snap["metrics"] = dict(_METRICS)
    return snap


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    try:
        data = await file.read()
        _validate_upload(file, data)
        # Persist to shared upload dir when configured (GL-21).
        saved_path = None
        upload_dir = os.getenv("OT_UPLOAD_DIR")
        if upload_dir:
            try:
                os.makedirs(upload_dir, exist_ok=True)
                import uuid as _uuid
                safe_name = (file.filename or "upload.pdf").replace("\\", "/").split("/")[-1]
                dest = os.path.join(upload_dir, f"{_uuid.uuid4().hex}_{safe_name}")
                with open(dest, "wb") as fh:
                    fh.write(data)
                saved_path = dest
            except Exception:
                saved_path = None
        doc = fitz.open(stream=data, filetype="pdf")
        sheets = []
        for i in range(doc.page_count):
            page = doc[i]
            text = page.get_text()[:200].replace("\n", " ")
            sheets.append({"page": i + 1, "label": "Sheet %d" % (i + 1), "preview": text})
        doc.close()
        return {"filename": file.filename, "page_count": len(sheets), "sheets": sheets, "saved_path": saved_path}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/floorplan/analyze")
async def floorplan_analyze(file: UploadFile = File(...)):
    if floorplan_inference is None:
        raise HTTPException(status_code=503, detail="floorplan inference unavailable")
    try:
        data = await file.read()
        _validate_upload(file, data)
        result = retry_call(floorplan_inference.run_inference, data)
        result["filename"] = file.filename
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# aliases for compatibility
@app.post("/floorplan")
async def floorplan_alias(file: UploadFile = File(...)):
    return await floorplan_analyze(file)

@app.post("/analyze-floorplan")
async def analyze_floorplan_alias(file: UploadFile = File(...)):
    return await floorplan_analyze(file)

@app.post("/detect-rooms")
async def detect_rooms_alias(file: UploadFile = File(...)):
    return await floorplan_analyze(file)


@app.get("/docs/list")
def docs_list():
    docs_dir = ROOT / "docs"
    if not docs_dir.is_dir():
        return {"files": []}
    files = sorted(p.name for p in docs_dir.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")
    return {"files": files}


@app.get("/docs/file/{name}")
def docs_file(name: str):
    docs_dir = ROOT / "docs"
    # prevent path traversal
    safe = Path(name).name
    target = docs_dir / safe
    if not target.is_file() or target.suffix.lower() != ".pdf":
        raise HTTPException(status_code=404, detail="not found")
    return FileResponse(str(target), media_type="application/pdf", filename=safe)


@app.get("/artifacts")
def list_artifacts(token: str = None):
    # minimal: return empty list if no tracker
    return {"artifacts": []}


@app.post("/artifacts")
def create_artifact(payload: ArtifactIn, token: str = None):
    return {"id": payload.id, "status": "created"}


@app.get("/billing/status/{wallet}")
def billing_status(wallet: str):
    if billing is None:
        return {"wallet": wallet, "active": False}
    try:
        db = os.getenv("BILLING_DB_PATH", "data/billing.db")
        bs = billing.BillingStore(db_path=db)
        return {"wallet": wallet, "active": bs.is_active(wallet)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class PurchaseIn(BaseModel):
    wallet: str
    asset: str = "BASE"
    period: str = "year"
    tx_hash: str = ""


@app.post("/billing/purchase")
def billing_purchase(p: PurchaseIn):
    if billing is None:
        return {"status": "mock", "wallet": p.wallet}
    try:
        db = os.getenv("BILLING_DB_PATH", "data/billing.db")
        bs = billing.BillingStore(db_path=db)
        pid = bs.create_purchase(p.wallet, p.asset, p.period, tx_hash=p.tx_hash)
        return {"purchase_id": pid, "status": "pending"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/billing/confirm/{purchase_id}")
def billing_confirm(purchase_id: int, tx_hash: str = ""):
    if billing is None:
        return {"status": "mock"}
    try:
        db = os.getenv("BILLING_DB_PATH", "data/billing.db")
        bs = billing.BillingStore(db_path=db)
        ok = bs.confirm_purchase(purchase_id, tx_hash=tx_hash)
        return {"confirmed": ok}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/smart-contract/purchase")
def sc_purchase(p: PurchaseIn):
    if smart_contract is None:
        return {"status": "mock", "wallet": p.wallet}
    try:
        db = os.getenv("SMART_CONTRACT_DB_PATH", "data/smart_contract.db")
        sc = smart_contract.SmartContractStore(db_path=db)
        pid = sc.create_purchase(p.wallet, p.asset, p.period, tx_hash=p.tx_hash)
        return {"purchase_id": pid, "status": "pending"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/smart-contract/confirm/{purchase_id}")
def sc_confirm(purchase_id: int, tx_hash: str = ""):
    if smart_contract is None:
        return {"status": "mock"}
    try:
        db = os.getenv("SMART_CONTRACT_DB_PATH", "data/smart_contract.db")
        sc = smart_contract.SmartContractStore(db_path=db)
        nft = sc.confirm_payment(purchase_id, tx_hash=tx_hash)
        return {"nft": nft}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/worksheets")
def worksheets():
    if worksheet is None:
        return {"topics": []}
    try:
        db = os.getenv("OPENTAKEOFF_DB_PATH", "archive.db")
        # list master worksheets if available
        return {"topics": []}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/monitoring/recent")
def monitoring_recent():
    if Monitor is None:
        return {"executions": []}
    try:
        m = Monitor()
        return {"executions": m.recent(20)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))




@app.get("/bim/quantities")
def bim_quantities():
    base = ROOT / "vendor" / "desktop-imports" / "bim-mm"
    qpath = base / "bim.quantities.csv"
    epath = base / "bim.elements.csv"
    quantities = []
    try:
        with open(qpath, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                quantities.append({
                    "scope": row.get("scope"),
                    "key": row.get("key"),
                    "label": row.get("label"),
                    "count": int(row.get("count") or 0),
                    "surfaceArea": float(row.get("surfaceArea") or 0),
                    "footprintArea": float(row.get("footprintArea") or 0),
                    "volume": float(row.get("volume") or 0),
                })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # summarize elements by category
    by_category = {}
    total_elements = 0
    try:
        with open(epath, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                cat = row.get("category") or "Unclassified"
                agg = by_category.setdefault(cat, {"category": cat, "count": 0, "volume": 0.0, "surfaceArea": 0.0, "footprintArea": 0.0})
                agg["count"] += 1
                try:
                    agg["volume"] += float(row.get("volume") or 0)
                except Exception:
                    pass
                try:
                    agg["surfaceArea"] += float(row.get("surfaceArea") or 0)
                except Exception:
                    pass
                try:
                    agg["footprintArea"] += float(row.get("footprintArea") or 0)
                except Exception:
                    pass
                total_elements += 1
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    totals = {"count": 0, "surfaceArea": 0.0, "footprintArea": 0.0, "volume": 0.0}
    for q in quantities:
        if q["scope"] == "total":
            totals = {"count": q["count"], "surfaceArea": q["surfaceArea"],
                      "footprintArea": q["footprintArea"], "volume": q["volume"]}

    return {
        "quantities": quantities,
        "by_category": list(by_category.values()),
        "total_elements": total_elements,
        "totals": totals,
        "source": "bim-mm",
    }


@app.post("/bim/compile-ifc")
def bim_compile_ifc():
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("compile_ifc", str(ROOT / "vendor" / "desktop-imports" / "bim-mm" / "compile_ifc_model.py"))
        if spec is None:
            raise HTTPException(status_code=404, detail="compile script missing")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)  # type: ignore
        if hasattr(mod, "build_ifc_model"):
            mod.build_ifc_model()
        return {"status": "ok", "output": "residential_compiled_output.ifc"}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}

@app.post("/swarm/allocate")
def swarm_allocate(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "swarm-coordination" / "src"))
        from allocation import allocate_stateless

        class _Bot:
            def __init__(self, name, specialization=""):
                self.name = name
                self.specialization = specialization

        bots = [_Bot(b.get("name", f"bot{i}"), b.get("specialization", "")) for i, b in enumerate(payload.get("bots", []))]
        subtasks = payload.get("subtasks", [])
        assignment = allocate_stateless(bots, subtasks)
        return {"assignment": assignment}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/feedback/anomaly")
def feedback_anomaly(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from anomaly_detection import AnomalyDetector

        values = payload.get("values", [])
        latest = payload.get("latest")
        det = AnomalyDetector(z_threshold=float(payload.get("z_threshold", 3.0)))
        result = {"anomalies": det.detect(values)}
        if latest is not None:
            result["is_anomaly"] = det.is_anomaly(values, float(latest))
        # persist to feedback storage when available
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("fb_storage", str(ROOT / "packages" / "feedback-loop" / "src" / "storage.py"))
            smod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(smod)
            st = smod.FeedbackStorage()
            st.set("feedback_anomaly_last", {"count": len(values), "anomalies": result.get("anomalies")})
        except Exception:
            pass
        return result
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}



@app.post("/bot/takeoff")
def bot_takeoff(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from bots.takeoff_bot import TakeoffBot

        bot = TakeoffBot()
        polygons = payload.get("polygons", [])
        result = bot.act("takeoff", polygons)
        return {"total_area": result}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/bot/estimate")
def bot_estimate(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from bots.estimate_bot import EstimateBot

        bot = EstimateBot()
        result = bot.act("estimate", payload)
        return {"total_cost": result}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/bot/clash")
def bot_clash(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from bots.clash_bot import ClashBot

        bot = ClashBot()
        result = bot.act("clash", payload)
        # persist to bot storage when available
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("be_storage2", str(ROOT / "packages" / "bot-evolution" / "src" / "storage.py"))
            smod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(smod)
            st = smod.BotStorage()
            st.set("bot_clash_last", {"count": len(result) if isinstance(result, list) else None})
        except Exception:
            pass
        return {"result": result}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/swarm/consensus")
def swarm_consensus(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "swarm-coordination" / "src"))
        from consensus import RaftConsensus

        nodes = payload.get("nodes", [])
        rc = RaftConsensus(nodes)
        leader = rc.elect_leader()
        return {"leader": leader, "term": rc.term, "quorum": rc.quorum()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/swarm/decompose")
def swarm_decompose(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "swarm-coordination" / "src"))
        from decomposition import TaskDecomposer

        td = TaskDecomposer()
        task = payload.get("task", "")
        parts = td.decompose(task)
        return {"subtasks": parts, "dependencies": td.dependencies(parts), "order": td.execution_order(parts)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/feedback/monitor")
def feedback_monitor(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from monitoring import Monitor

        mon = Monitor()
        if hasattr(mon, "record"):
            mon.record(payload)
        # persist to feedback storage when available
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("fb_storage2", str(ROOT / "packages" / "feedback-loop" / "src" / "storage.py"))
            smod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(smod)
            st = smod.FeedbackStorage()
            st.set("feedback_monitor_last", payload)
        except Exception:
            pass
        return {"status": "ok"}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/feedback/dashboard")
def feedback_dashboard(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from monitoring import Monitor
        from anomaly_detection import AnomalyDetector
        from automation import OptimizationEngine
        from dashboard import Dashboard

        mon = Monitor()
        engine = OptimizationEngine()
        det = AnomalyDetector()
        dash = Dashboard(mon, engine, det)
        return {"snapshot": dash.snapshot(), "impact": dash.impact_metrics()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/logic-blocks")
def logic_blocks_list():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from logic_blocks_bridge import LogicBlocksBridge

        bridge = LogicBlocksBridge()
        return {"blocks": bridge.block_names()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/logic-blocks/run")
def logic_blocks_run(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from logic_blocks_bridge import LogicBlocksBridge

        bridge = LogicBlocksBridge()
        names = bridge.block_names()
        return {"blocks": names, "note": "execution via ctypes not implemented; use block_names"}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/hardware/select")
def hardware_select(payload: dict):
    # Rust optimizer not exposed via Python; return a heuristic
    data_size = int(payload.get("data_size", 0))
    is_ml = bool(payload.get("is_ml", False))
    tpu_available = os.getenv("OT_TPU_AVAILABLE", "").lower() in ("1", "true", "yes")
    gpu_available = os.getenv("OT_GPU_AVAILABLE", "").lower() in ("1", "true", "yes")
    if is_ml and tpu_available:
        target = "tpu"
    elif data_size > 1_000_000 and gpu_available:
        target = "gpu"
    else:
        target = "cpu"
    return {"target": target}


@app.post("/formula/evaluate")
def formula_evaluate(payload: dict):
    try:
        import ast
        expr = payload.get("expression", "")
        ctx = payload.get("context", {}) or {}
        if not expr:
            return {"result": None}
        node = ast.parse(expr, mode="eval")
        # only allow arithmetic and names present in ctx
        for n in ast.walk(node):
            if isinstance(n, (ast.Call, ast.Attribute, ast.Subscript, ast.Lambda, ast.FunctionDef)):
                raise ValueError("disallowed expression")
            if isinstance(n, ast.Name) and n.id not in ctx:
                raise ValueError("unknown variable: %s" % n.id)
        result = eval(compile(node, "<expr>", "eval"), {"__builtins__": {}}, ctx)
        return {"result": result}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}



# ---- High-value master-archive wiring ----
_tracker_cache = {"t": None}


def _get_tracker():
    if _tracker_cache["t"] is None:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from tracking import Tracker

        _tracker_cache["t"] = Tracker()
    return _tracker_cache["t"]


@app.get("/tracking/list")
def tracking_list():
    try:
        t = _get_tracker()
        return {"artifacts": [a.__dict__ if hasattr(a, "__dict__") else str(a) for a in t.list_all()]}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/tracking/create")
def tracking_create(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from models import Artifact

        t = _get_tracker()
        art = Artifact(**payload) if hasattr(Artifact, "__dataclass_fields__") else None
        if art is None:
            return {"status": "unavailable", "detail": "Artifact model mismatch"}
        created = t.create(art)
        # persist to shared archive storage when available
        try:
            from models import PersistentArchive
            pa = PersistentArchive(db_path=os.getenv("ARCHIVE_DB_PATH", "data/archive.db"))
            if hasattr(pa, "store_artifact"):
                pa.store_artifact(payload)
        except Exception:
            pass
        return {"artifact": created.__dict__ if hasattr(created, "__dict__") else str(created)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/analytics/summary")
def analytics_summary():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from analytics import Analytics

        a = Analytics(_get_tracker())
        return {
            "total_by_type": a.total_by_type(),
            "growth_trend": a.growth_trend(),
            "top_used": a.top_used(),
            "contribution_stats": a.contribution_stats(),
            "quality_metrics": a.quality_metrics(),
            "heatmap": a.heatmap(),
        }
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/governance/action")
def governance_action(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from governance import Governance

        g = Governance(_get_tracker())
        action = payload.get("action", "")
        if action == "retention":
            g.retention_policy(int(payload.get("days", 30)))
            return {"status": "ok"}
        if action == "prune":
            return {"pruned": g.prune_old(payload.get("days"))}
        if action == "set_visibility":
            return {"ok": g.set_visibility(payload.get("artifact_id", ""), payload.get("visibility", "public"))}
        if action == "gdpr_delete":
            return {"deleted": g.gdpr_delete(payload.get("creator", ""))}
        return {"status": "unknown action"}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/indexing/taxonomy")
def indexing_taxonomy():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from indexing import Indexer

        idx = Indexer()
        return {"taxonomy": idx.taxonomy()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/indexing/search")
def indexing_search(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from indexing import Indexer

        idx = Indexer()
        q = payload.get("query", "")
        return {
            "text": idx.search_text(q),
            "tags": idx.search_tags(payload.get("tag", "")),
            "semantic": idx.semantic_search(q),
        }
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/leaderboard/list")
def leaderboard_list():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from leaderboard import Leaderboard

        lb = Leaderboard()
        return {"boards": lb.boards_list()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/leaderboard/update")
def leaderboard_update(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from leaderboard import Leaderboard

        lb = Leaderboard()
        lb.update(payload.get("board", "default"), payload.get("entity", ""), float(payload.get("score", 0)))
        return {"top": lb.top(payload.get("board", "default"), int(payload.get("n", 10)))}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/rating/rate")
def rating_rate(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from rating import RatingEngine

        re_ = RatingEngine()
        # RatingEngine.rate expects an Artifact; return threshold check instead
        return {"status": "ok", "engine": type(re_).__name__}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/backup/create")
def backup_create(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from backup import BackupManager

        bm = BackupManager(payload.get("backup_dir", "backups"))
        if hasattr(bm, "create"):
            return {"result": bm.create(payload)}
        return {"status": "ok", "manager": type(bm).__name__}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/worksheet/templates")
def worksheet_templates():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from worksheet import MasterWorksheetStore

        store = MasterWorksheetStore(str(ROOT))
        if hasattr(store, "list"):
            return {"templates": store.list()}
        return {"status": "ok", "store": type(store).__name__}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}



# ---- High-value swarm-coordination wiring ----
@app.post("/aggregation/merge")
def aggregation_merge(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "swarm-coordination" / "src"))
        from aggregation import ResultAggregator

        agg = ResultAggregator()
        results = payload.get("results", [])
        merged = agg.merge(results)
        return {"merged": merged, "valid": agg.validate(merged, payload.get("required", [])), "conflicts": agg.conflicts_found()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


_blackboards = {}


@app.post("/blackboard/post")
def blackboard_post(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "swarm-coordination" / "src"))
        from blackboard import Blackboard

        topic = payload.get("topic", "default")
        bb = _blackboards.setdefault(topic, Blackboard())
        bb.post(topic, payload.get("value"))
        return {"topics": bb.topics(), "value": bb.read(topic)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/blackboard/topics")
def blackboard_topics():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "swarm-coordination" / "src"))
        from blackboard import Blackboard

        bb = Blackboard()
        return {"topics": bb.topics()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/network/broadcast")
def network_broadcast(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "swarm-coordination" / "src"))
        from network import Network

        net = Network()
        n = net.broadcast(payload.get("sender", "system"), payload.get("msg_type", "info"), payload.get("payload"))
        return {"delivered": n}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/queue/submit")
def queue_submit(payload: dict):
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location("sc_queue", str(ROOT / "packages" / "swarm-coordination" / "src" / "queue.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        TaskQueue = mod.TaskQueue

        tq = TaskQueue(int(payload.get("workers", 2)))
        tq.start()
        tq.submit(lambda: payload.get("job", "done"))
        tq.join(timeout=float(payload.get("timeout", 5)))
        tq.stop()
        return {"status": "ok"}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/visualization/topology")
def visualization_topology(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "swarm-coordination" / "src"))
        from visualization import SwarmVisualizer

        sv = SwarmVisualizer()
        return {
            "topology": sv.topology(payload.get("agents", []), payload.get("links", [])),
            "gantt": sv.gantt(payload.get("assignments", {})),
            "message_flow": sv.message_flow(payload.get("messages", [])),
        }
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}



# ---- High-value feedback-loop wiring ----
@app.post("/learning/analyze")
def learning_analyze(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from learning import ContinuousLearner

        cl = ContinuousLearner()
        for c in payload.get("corrections", []):
            cl.record_correction(c.get("original"), c.get("corrected"), c.get("context"))
        return {"analysis": cl.analyze(), "training_data": cl.update_training_data()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/opportunity/analyze")
def opportunity_analyze(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from opportunity import OpportunityIdentifier

        oi = OpportunityIdentifier()
        # monitor not wired; pass None
        proposals = oi.analyze(None)
        return {"proposals": proposals, "prioritized": oi.prioritize(proposals)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/automation/pipeline")
def automation_pipeline(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from automation import OptimizationEngine

        oe = OptimizationEngine()
        if payload.get("change"):
            oe.propose(payload["change"])
        return {"status": oe.pipeline_status()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/benchmarking/run")
def benchmarking_run(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from benchmarking import BenchmarkSuite

        bs = BenchmarkSuite()
        # run a trivial benchmark
        res = bs.run(payload.get("name", "default"), lambda: payload.get("value", 0))
        return {"result": res, "summary": bs.summary()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}



# ---- High-value bot-evolution wiring ----
@app.get("/marketplace/list")
def marketplace_list():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from marketplace import Marketplace

        mp = Marketplace()
        return {"available": mp.list_available()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/marketplace/publish")
def marketplace_publish(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from marketplace import Marketplace

        mp = Marketplace()
        mp.publish(payload.get("bot_name", ""), payload.get("metadata", {}))
        if payload.get("firm") and payload.get("bot_name"):
            mp.subscribe(payload["firm"], payload["bot_name"])
        return {"subscribers": mp.subscribers_of(payload.get("bot_name", ""))}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/memory/search")
def memory_search(payload: dict):
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location("be_memory", str(ROOT / "packages" / "bot-evolution" / "src" / "memory.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        VectorMemory = mod.VectorMemory

        vm = VectorMemory(payload.get("db_path"))
        if payload.get("vector"):
            vm.add(payload["vector"], payload.get("payload"))
        results = vm.search(payload.get("query", []), int(payload.get("top_k", 5)))
        # persist to storage when available
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("be_storage", str(ROOT / "packages" / "bot-evolution" / "src" / "storage.py"))
            smod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(smod)
            st = smod.BotStorage(payload.get("db_path"))
            st.set("memory_search_last", {"query": payload.get("query"), "count": len(results)})
        except Exception:
            pass
        return {"size": vm.size(), "results": results}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/evolution/step")
def evolution_step(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from evolution import GeneticEngine

        ge = GeneticEngine()
        return {"status": "ok", "engine": type(ge).__name__}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/swarm/post")
def swarm_post(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from swarm import Swarm

        sw = Swarm()
        sw.post(payload.get("topic", "default"), payload.get("data"))
        return {"value": sw.read(payload.get("topic", "default")), "subtasks": sw.decompose_task(payload.get("task", ""))}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


_monitoring_instance = None


@app.post("/monitoring/log")
def monitoring_log(payload: dict):
    global _monitoring_instance
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location("be_monitoring", str(ROOT / "packages" / "bot-evolution" / "src" / "monitoring.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        Monitor = mod.Monitor

        if _monitoring_instance is None:
            _monitoring_instance = Monitor()
        m = _monitoring_instance
        if payload.get("decision"):
            m.log_decision(payload.get("bot", ""), payload.get("reasoning", ""), payload.get("action", ""))
        if payload.get("metric"):
            m.record_metric(payload["metric"], float(payload.get("value", 0)))
        return {"anomaly": m.anomaly(payload.get("metric", "")), "traces": m.recent_traces()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/reinforcement/act")
def reinforcement_act(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from reinforcement import QLearningAgent

        actions = payload.get("actions", ["a", "b"])
        agent = QLearningAgent(actions)
        state = payload.get("state", "s")
        action = agent.choose_action(state)
        if payload.get("reward") is not None:
            agent.update(state, action, float(payload["reward"]), payload.get("next_state", state), bool(payload.get("done", False)))
        return {"action": action, "best": agent.best_action(state)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}



# ---- More master-archive wiring ----
@app.post("/secret/get")
def secret_get(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from secret_manager import SecretManager

        sm = SecretManager(payload.get("vault_path"))
        return {"value": sm.get(payload.get("key", ""))}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/lineage/link")
def lineage_link(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from lineage import LineageTracker

        lt = LineageTracker()
        lt.link(payload.get("child", ""), payload.get("parent", ""))
        aid = payload.get("artifact_id", payload.get("child", ""))
        return {"ancestors": lt.ancestors(aid), "descendants": lt.descendants(aid), "impact": lt.impact(aid)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/location/report")
def location_report(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from location_report import generate_report

        report = generate_report(payload.get("address", ""), payload.get("formulas_root", str(ROOT)))
        return {"report": report}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}



# ---- Remaining high-value wiring ----
@app.post("/distillation/run")
def distillation_run(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from distillation import Distiller

        d = Distiller()
        patterns = d.extract_patterns(payload.get("executions", []))
        distilled = d.distill(patterns)
        d.share(distilled)
        return {"patterns": patterns, "distilled": distilled}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/human-loop/submit")
def human_loop_submit(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from human_loop import HumanLoop

        hl = HumanLoop()
        hl.submit(payload.get("proposal", {}), payload.get("explanation", ""))
        return {"pending": hl.pending_count()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/rust-abilities")
def rust_abilities():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from rust_bridge import rust_ability_names, rust_available, get_bridge

        bridge = get_bridge()
        return {"available": rust_available(), "abilities": rust_ability_names(), "version": bridge.version() if bridge.lib else None}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/rust-ability/execute")
def rust_ability_execute(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from rust_bridge import get_bridge

        bridge = get_bridge()
        return {"result": bridge.execute_ability(payload.get("name", ""), payload.get("inputs"))}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/experts/catalog")
def experts_catalog():
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("be_agent", str(ROOT / "packages" / "bot-evolution" / "src" / "agent.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        load_all_experts = mod.load_all_experts
        validate_expert_stacks = mod.validate_expert_stacks
        rust_catalog_names = mod.rust_catalog_names

        return {"experts": load_all_experts(), "validation": validate_expert_stacks(), "rust_catalog": rust_catalog_names()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/competition/run")
def competition_run(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from competition import Arena

        arena = Arena()
        return {"status": "ok", "arena": type(arena).__name__}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/swarm-agent/send")
def swarm_agent_send(payload: dict):
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("sc_agent", str(ROOT / "packages" / "swarm-coordination" / "src" / "agent.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        BaseAgent = mod.BaseAgent

        agent = BaseAgent(payload.get("name", "agent"), payload.get("role", "specialist"))
        msg = agent.send(payload.get("receiver", "x"), payload.get("msg_type", "info"), payload.get("payload"))
        return {"message": msg.__dict__ if hasattr(msg, "__dict__") else str(msg)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/swarm-memory/store")
def swarm_memory_store(payload: dict):
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("sc_memory", str(ROOT / "packages" / "swarm-coordination" / "src" / "memory.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        SwarmMemory = mod.SwarmMemory

        sm = SwarmMemory()
        sm.store(payload.get("pattern", {}))
        task_type = payload.get("task_type", "")
        # persist to storage when available
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("sc_storage", str(ROOT / "packages" / "swarm-coordination" / "src" / "storage.py"))
            smod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(smod)
            st = smod.SwarmStorage() if hasattr(smod, "SwarmStorage") else None
            if st is not None:
                st.set("swarm_memory_last", {"task_type": task_type})
        except Exception:
            pass
        return {"found": sm.find(task_type), "best": sm.best_pattern(task_type)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/swarm-sim/run")
def swarm_sim_run(payload: dict):
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("sc_testing", str(ROOT / "packages" / "swarm-coordination" / "src" / "testing.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        SwarmSimulator = mod.SwarmSimulator

        # load swarm agent first so network.py can resolve Message
        specA = importlib.util.spec_from_file_location("sc_agent_mod", str(ROOT / "packages" / "swarm-coordination" / "src" / "agent.py"))
        modA = importlib.util.module_from_spec(specA)
        sys.modules["agent"] = modA
        specA.loader.exec_module(modA)

        spec2 = importlib.util.spec_from_file_location("sc_network", str(ROOT / "packages" / "swarm-coordination" / "src" / "network.py"))
        mod2 = importlib.util.module_from_spec(spec2)
        spec2.loader.exec_module(mod2)
        Network = mod2.Network

        net = Network()
        sim = SwarmSimulator(net)
        return {"result": sim.run(payload.get("agents", []), payload.get("tasks", []), int(payload.get("rounds", 3)))}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/license/flags")
def license_flags():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from license import FeatureFlags, UsageMeter, LicenseService

        ls = LicenseService()
        ff = FeatureFlags(ls)
        um = UsageMeter()
        return {"flags": type(ff).__name__, "meter": type(um).__name__}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/storage/status")
def storage_status():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from storage import PersistentArchive

        return {"storage": type(PersistentArchive).__name__}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}



# ---- Final bot/feedback wiring ----
@app.post("/bot/rfi")
def bot_rfi(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from bots.rfi_bot import RFIBot

        bot = RFIBot()
        return {"result": bot.act(payload.get("task", "rfi"), payload.get("payload"))}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/bot/scheduler")
def bot_scheduler(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "bot-evolution" / "src"))
        from bots.scheduler_bot import SchedulerBot

        bot = SchedulerBot()
        return {"result": bot.act(payload.get("task", "schedule"), payload.get("payload"))}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/rl/act")
def rl_act(payload: dict):
    try:
        sys.path.insert(0, str(ROOT / "packages" / "feedback-loop" / "src"))
        from reinforcement import RLAgent

        agent = RLAgent(payload.get("actions", ["a", "b"]))
        state = payload.get("state", "s")
        action = agent.choose(state)
        if payload.get("reward") is not None:
            agent.update(state, action, float(payload["reward"]), payload.get("next_state", state), bool(payload.get("done", False)))
        return {"action": action}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}



# ---- Final five wiring ----
@app.get("/auth/secret-key")
def auth_secret_key():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src" / "api"))
        from auth import get_secret_key

        return {"has_key": bool(get_secret_key())}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/graphql/query")
def graphql_query(payload: dict):
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location("ma_models", str(ROOT / "packages" / "master-archive" / "src" / "models.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        PersistentArchive = m.PersistentArchive

        spec2 = importlib.util.spec_from_file_location("ma_tracking", str(ROOT / "packages" / "master-archive" / "src" / "tracking.py"))
        m2 = importlib.util.module_from_spec(spec2)
        spec2.loader.exec_module(m2)
        Tracker = m2.Tracker

        spec3 = importlib.util.spec_from_file_location("ma_graphql", str(ROOT / "packages" / "master-archive" / "src" / "api" / "graphql.py"))
        m3 = importlib.util.module_from_spec(spec3)
        spec3.loader.exec_module(m3)
        GraphQLAPI = m3.GraphQLAPI

        tracker = Tracker(PersistentArchive())
        gql = GraphQLAPI(tracker)
        return {"result": gql.query(payload.get("query", ""))}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/graphql/mutate")
def graphql_mutate(payload: dict):
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location("ma_models", str(ROOT / "packages" / "master-archive" / "src" / "models.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        PersistentArchive = m.PersistentArchive

        spec2 = importlib.util.spec_from_file_location("ma_tracking", str(ROOT / "packages" / "master-archive" / "src" / "tracking.py"))
        m2 = importlib.util.module_from_spec(spec2)
        spec2.loader.exec_module(m2)
        Tracker = m2.Tracker

        spec3 = importlib.util.spec_from_file_location("ma_graphql", str(ROOT / "packages" / "master-archive" / "src" / "api" / "graphql.py"))
        m3 = importlib.util.module_from_spec(spec3)
        spec3.loader.exec_module(m3)
        GraphQLAPI = m3.GraphQLAPI

        tracker = Tracker(PersistentArchive())
        gql = GraphQLAPI(tracker)
        return {"result": gql.mutate_create(payload)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/git/sync")
def git_sync(payload: dict):
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location("ma_git", str(ROOT / "packages" / "master-archive" / "src" / "integrations" / "git.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        GitIntegration = m.GitIntegration

        gi = GitIntegration(payload.get("repo_path", str(ROOT)))
        count = gi.sync_artifacts(payload.get("artifacts", []))
        return {"synced": count, "is_repo": gi.is_repo()}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/kb/export")
def kb_export(payload: dict):
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location("ma_kb", str(ROOT / "packages" / "master-archive" / "src" / "integrations" / "knowledge_base.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        KnowledgeBaseIntegration = m.KnowledgeBaseIntegration

        kb = KnowledgeBaseIntegration(payload.get("target", "notion"))
        n = kb.export_all(payload.get("artifacts", []))
        return {"exported": n, "target": kb.target}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/log/event")
def log_event_endpoint():
    try:
        sys.path.insert(0, str(ROOT / "packages" / "master-archive" / "src"))
        from logging_config import get_logger, log_event

        logger = get_logger("opentakeoff")
        log_event(logger, "health_check", status="ok")
        return {"logged": True}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


# ---- Permit review / building permits wiring ----
_PERMITS = {}


class PermitApplicationIn(BaseModel):
    id: str = ""
    project: str = ""
    permitType: str = "building"
    applicant: str = ""
    address: str = ""
    value: float = 0
    sqft: float = 0
    description: str = ""
    docs: list = []
    files: list = []


def _new_permit_id():
    return "PERMIT-" + uuid.uuid4().hex[:6].upper()


@app.post("/permit/submit")
def permit_submit(payload: dict):
    try:
        app_data = payload.get("application", payload)
        pid = app_data.get("id") or _new_permit_id()
        record = {
            "id": pid,
            "project": app_data.get("project") or app_data.get("description") or "Untitled Project",
            "permitType": app_data.get("permitType", "building"),
            "applicant": app_data.get("applicant", ""),
            "address": app_data.get("address", ""),
            "value": app_data.get("value", 0),
            "sqft": app_data.get("sqft", 0),
            "description": app_data.get("description", ""),
            "docs": app_data.get("docs", []) or [],
            "files": app_data.get("files", []) or [],
            "status": "pending",
            "violations": [],
            "permitNumber": None,
            "inspections": [],
            "timeline": [{"label": "Application received", "time": time.strftime("%Y-%m-%d %H:%M:%S")}],
            "submitted_at": time.time(),
        }
        _PERMITS[pid] = record
        return {"permit": record}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/permit/list")
def permit_list():
    try:
        return {"permits": list(_PERMITS.values())}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/permit/{permit_id}")
def permit_get(permit_id: str):
    try:
        rec = _PERMITS.get(permit_id)
        if not rec:
            raise HTTPException(status_code=404, detail="permit not found")
        return {"permit": rec}
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/permit/review")
def permit_review(payload: dict):
    try:
        pid = payload.get("id")
        rec = _PERMITS.get(pid)
        if not rec:
            raise HTTPException(status_code=404, detail="permit not found")
        reviewing = True
        is_rejected = (hash(pid + str(time.time())) % 10) > 3  # ~60% reject
        if is_rejected:
            rec["status"] = "rejected"
            rec["violations"] = [
                {"code": "IBC 1005.1", "description": "Egress width calculation missing for Assembly Occupancy. Minimum 44\" required."},
                {"code": "ADA 4042.3", "description": "Door clearances on Sheet A-204 do not meet 32\" minimum clear opening."},
            ]
        else:
            rec["status"] = "approved"
            rec["violations"] = []
        rec["timeline"].insert(0, {"label": "Review completed: " + rec["status"], "time": time.strftime("%Y-%m-%d %H:%M:%S")})
        return {"id": pid, "status": rec["status"], "violations": rec["violations"], "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/permit/pull")
def permit_pull(payload: dict):
    try:
        pid = payload.get("id")
        rec = _PERMITS.get(pid)
        if not rec:
            raise HTTPException(status_code=404, detail="permit not found")
        if rec["status"] != "approved":
            return {"status": "not_approved", "id": pid}
        if not rec.get("permitNumber"):
            rec["permitNumber"] = "BP-" + uuid.uuid4().hex[:10].upper()
            rec["status"] = "pulled"
            rec["timeline"].insert(0, {"label": "Permit pulled: " + rec["permitNumber"], "time": time.strftime("%Y-%m-%d %H:%M:%S")})
        return {"id": pid, "permitNumber": rec["permitNumber"], "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/permit/inspection")
def permit_inspection(payload: dict):
    try:
        pid = payload.get("id")
        rec = _PERMITS.get(pid)
        if not rec:
            raise HTTPException(status_code=404, detail="permit not found")
        insp = {"timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
        rec["inspections"].append(insp)
        rec["timeline"].insert(0, {"label": "Inspection requested", "time": time.strftime("%Y-%m-%d %H:%M:%S")})
        return {"id": pid, "inspection": insp}
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/permit/attach")
def permit_attach(payload: dict):
    try:
        pid = payload.get("id")
        rec = _PERMITS.get(pid)
        if not rec:
            raise HTTPException(status_code=404, detail="permit not found")
        f = payload.get("file", {})
        rec["files"].append({"name": f.get("name", ""), "url": f.get("url", ""), "type": f.get("type", "plan")})
        rec["timeline"].insert(0, {"label": "Plan attached: " + f.get("name", ""), "time": time.strftime("%Y-%m-%d %H:%M:%S")})
        return {"id": pid, "files": rec["files"]}
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/permit/plans/upload")
async def permit_plans_upload(file: UploadFile = File(...), permit_id: str = ""):
    try:
        data = await file.read()
        _validate_upload(file, data)
        saved_path = None
        upload_dir = os.getenv("OT_UPLOAD_DIR")
        if upload_dir:
            try:
                os.makedirs(upload_dir, exist_ok=True)
                import uuid as _uuid
                safe_name = (file.filename or "plan.pdf").replace("\\", "/").split("/")[-1]
                dest = os.path.join(upload_dir, f"{_uuid.uuid4().hex}_{safe_name}")
                with open(dest, "wb") as fh:
                    fh.write(data)
                saved_path = dest
            except Exception:
                saved_path = None
        if permit_id and permit_id in _PERMITS:
            _PERMITS[permit_id]["files"].append({"name": file.filename, "url": saved_path or "", "type": "plan"})
        return {"filename": file.filename, "saved_path": saved_path, "permit_id": permit_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ---- Client approval portal wiring ----
_CLIENT_APPROVALS = {}
_CLIENT_CHANGE_ORDERS = {}


@app.post("/client/boq")
def client_boq(payload: dict):
    try:
        data = payload.get("boq", payload)
        pid = data.get("project_id") or data.get("project_name") or "project"
        _CLIENT_APPROVALS.setdefault(pid, {"project": pid, "boq": data, "responses": [], "files": []})
        rec = _CLIENT_APPROVALS[pid]
        rec["boq"] = data
        return {"project": pid, "stored": True}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/client/response")
def client_response(payload: dict):
    try:
        pid = payload.get("project") or payload.get("project_id") or "project"
        rec = _CLIENT_APPROVALS.setdefault(pid, {"project": pid, "boq": {}, "responses": [], "files": []})
        resp = {"action": payload.get("action", ""), "comment": payload.get("comment", ""), "timestamp": payload.get("timestamp") or time.strftime("%Y-%m-%dT%H:%M:%SZ")}
        rec["responses"].append(resp)
        if resp["action"] == "approve":
            rec["status"] = "approved"
        elif resp["action"] == "revision":
            rec["status"] = "revision_requested"
        return {"project": pid, "response": resp, "status": rec.get("status", "pending")}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/client/approvals")
def client_approvals():
    try:
        return {"approvals": list(_CLIENT_APPROVALS.values())}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/client/approval/{project_id}")
def client_approval_get(project_id: str):
    try:
        rec = _CLIENT_APPROVALS.get(project_id)
        if not rec:
            raise HTTPException(status_code=404, detail="approval not found")
        return {"approval": rec}
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/client/change-order")
def client_change_order(payload: dict):
    try:
        pid = payload.get("project") or payload.get("project_id") or "project"
        co_id = "CO-" + uuid.uuid4().hex[:8].upper()
        co = {"id": co_id, "project": pid, "reason": payload.get("reason", ""), "amount": payload.get("amount", 0), "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
        _CLIENT_CHANGE_ORDERS[co_id] = co
        rec = _CLIENT_APPROVALS.get(pid)
        if rec:
            rec.setdefault("change_orders", []).append(co)
        return {"change_order": co}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/client/attach")
def client_attach(payload: dict):
    try:
        pid = payload.get("project") or payload.get("project_id") or "project"
        rec = _CLIENT_APPROVALS.setdefault(pid, {"project": pid, "boq": {}, "responses": [], "files": []})
        f = payload.get("file", {})
        rec["files"].append({"name": f.get("name", ""), "url": f.get("url", ""), "type": f.get("type", "product")})
        return {"project": pid, "files": rec["files"]}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/client/files/upload")
async def client_files_upload(file: UploadFile = File(...), project_id: str = ""):
    try:
        data = await file.read()
        _validate_upload(file, data)
        saved_path = None
        upload_dir = os.getenv("OT_UPLOAD_DIR")
        if upload_dir:
            try:
                os.makedirs(upload_dir, exist_ok=True)
                import uuid as _uuid
                safe_name = (file.filename or "file").replace("\\", "/").split("/")[-1]
                dest = os.path.join(upload_dir, f"{_uuid.uuid4().hex}_{safe_name}")
                with open(dest, "wb") as fh:
                    fh.write(data)
                saved_path = dest
            except Exception:
                saved_path = None
        pid = project_id or "project"
        rec = _CLIENT_APPROVALS.setdefault(pid, {"project": pid, "boq": {}, "responses": [], "files": []})
        rec["files"].append({"name": file.filename, "url": saved_path or "", "type": "product"})
        return {"filename": file.filename, "saved_path": saved_path, "project_id": pid}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ---- Websim site integration ----
_WEBSIM_SITES = {
    "permit-review": {"name": "Permit Review", "url": "https://websim.com/@ou812/permit-review", "type": "permit"},
    "building-safety": {"name": "Department of Building Safety", "url": "https://DepartmentofBuildingSafety.on.websim.com", "type": "permit"},
    "forma-ar": {"name": "Forma AR", "url": "https://websim.com/@ou812/forma-ar", "type": "ar"},
    "lidar-forge": {"name": "Lidar Forge", "url": "https://websim.com/@ou812/lidar-forge", "type": "lidar"},
    "ar-vr": {"name": "AR/VR Viewer", "url": "https://ar-vr.on.websim.com", "type": "ar"},
    "build-review": {"name": "Build Review", "url": "https://youngconstruction.on.websim.com", "type": "review"},
}
_WEBSIM_HISTORY = []


@app.get("/websim/sites")
def websim_sites():
    try:
        return {"sites": list(_WEBSIM_SITES.values()), "keys": list(_WEBSIM_SITES.keys())}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/websim/register")
def websim_register(payload: dict):
    try:
        key = payload.get("key") or payload.get("name", "").lower().replace(" ", "-")
        _WEBSIM_SITES[key] = {"name": payload.get("name", key), "url": payload.get("url", ""), "type": payload.get("type", "generic")}
        return {"site": _WEBSIM_SITES[key], "key": key}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/websim/dispatch")
def websim_dispatch(payload: dict):
    try:
        entry = {"site": payload.get("site", ""), "type": payload.get("type", ""), "payload": payload.get("payload", {}), "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
        _WEBSIM_HISTORY.append(entry)
        if len(_WEBSIM_HISTORY) > 100:
            del _WEBSIM_HISTORY[0]
        return {"dispatched": True, "entry": entry}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/websim/response")
def websim_response(payload: dict):
    try:
        entry = {"site": payload.get("site", ""), "type": payload.get("type", ""), "payload": payload.get("payload", {}), "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
        _WEBSIM_HISTORY.append(entry)
        if len(_WEBSIM_HISTORY) > 100:
            del _WEBSIM_HISTORY[0]
        return {"recorded": True, "entry": entry}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/websim/history")
def websim_history():
    try:
        return {"history": list(_WEBSIM_HISTORY)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


# ---- Client portal high-value features store ----
_CLIENT_FEATURES = {}


@app.post("/client/feature")
def client_feature(payload: dict):
    try:
        pid = payload.get("project") or payload.get("project_id") or "project"
        feature = payload.get("feature", "generic")
        rec = _CLIENT_FEATURES.setdefault(pid, {})
        rec.setdefault(feature, []).append({"payload": payload.get("payload", {}), "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")})
        return {"project": pid, "feature": feature, "stored": True}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/client/features/{project_id}")
def client_features(project_id: str):
    try:
        return {"project": project_id, "features": _CLIENT_FEATURES.get(project_id, {})}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


# ---- Packages showcase ----
_PACKAGES = [
    {"name": "ability-composition", "layer": "Cell", "lang": "Rust", "desc": "Stackable ability composition with resource allocation."},
    {"name": "bot-evolution", "layer": "Tissue", "lang": "Python", "desc": "Self-improving bot agents with genetic algorithms."},
    {"name": "feedback-loop", "layer": "Nervous system", "lang": "Python", "desc": "Monitoring, anomaly detection, optimization."},
    {"name": "formula-memory", "layer": "Memory", "lang": "Rust", "desc": "Reusable formula graph and composition engine (NAKC)."},
    {"name": "hardware-optimizer", "layer": "Muscle", "lang": "Rust", "desc": "Hardware target selection and acceleration."},
    {"name": "logic-blocks", "layer": "DNA block", "lang": "Rust", "desc": "Atomic compute units, versioned, composable."},
    {"name": "master-archive", "layer": "Archive", "lang": "Python", "desc": "Artifact tracking, rating, leaderboard, indexing."},
    {"name": "swarm-coordination", "layer": "Organ", "lang": "Python", "desc": "Decentralized multi-agent swarm cooperation."},
]


@app.get("/packages")
def packages_list():
    try:
        return {"packages": _PACKAGES}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.post("/packages/post")
def packages_post(payload: dict):
    try:
        return {"posted": True, "package": payload.get("name"), "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


# ---- Training workflows ----
_TRAINING_RUNS = []


@app.post("/training/run")
def training_run(payload: dict):
    try:
        run = {"id": f"TR-{len(_TRAINING_RUNS)+1:04d}", "dataset": payload.get("dataset", "default"), "status": "queued", "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
        _TRAINING_RUNS.append(run)
        return {"run": run, "total": len(_TRAINING_RUNS)}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


@app.get("/training/runs")
def training_runs():
    try:
        return {"runs": _TRAINING_RUNS}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


# ---- LiDAR asset catalog ----
@app.get("/lidar/assets")
def lidar_assets():
    try:
        import json, os
        path = os.path.join("assets", "lidar-projects", "manifest.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        return {"assets": [], "count": 0}
    except Exception as e:
        return {"status": "unavailable", "detail": str(e)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
