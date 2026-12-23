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

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import fitz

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

app = FastAPI(title="OpenTakeoff Pro API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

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


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
PY