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
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import time
import collections
import fitz
import csv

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

# CORS allowlist from env (comma-separated). Defaults to local dev origins.
_cors_raw = os.getenv("OT_CORS_ORIGINS", "http://localhost:3000,http://localhost:5173,http://localhost:8000,http://127.0.0.1:5173")
_cors_origins = [o.strip() for o in _cors_raw.split(",") if o.strip()]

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


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    try:
        data = await file.read()
        _validate_upload(file, data)
        doc = fitz.open(stream=data, filetype="pdf")
        sheets = []
        for i in range(doc.page_count):
            page = doc[i]
            text = page.get_text()[:200].replace("\n", " ")
            sheets.append({"page": i + 1, "label": "Sheet %d" % (i + 1), "preview": text})
        doc.close()
        return {"filename": file.filename, "page_count": len(sheets), "sheets": sheets}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/floorplan/analyze")
async def floorplan_analyze(file: UploadFile = File(...)):
    if floorplan_inference is None:
        raise HTTPException(status_code=503, detail="floorplan inference unavailable")
    try:
        data = await file.read()
        _validate_upload(file, data)
        result = floorplan_inference.run_inference(data)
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
        db = os.getenv("BILLING_DB_PATH", "billing.db")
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
        db = os.getenv("BILLING_DB_PATH", "billing.db")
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
        db = os.getenv("BILLING_DB_PATH", "billing.db")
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
        db = os.getenv("SMART_CONTRACT_DB_PATH", "smart_contract.db")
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
        db = os.getenv("SMART_CONTRACT_DB_PATH", "smart_contract.db")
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

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
PY