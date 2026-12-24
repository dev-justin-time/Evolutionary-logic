"""Demo: instantiate storage modules to create database files."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DBDIR = Path(__file__).resolve().parent / "db"
DBDIR.mkdir(exist_ok=True)

# add package src paths
for pkg in ["bot-evolution", "swarm-coordination", "feedback-loop", "master-archive"]:
    sys.path.insert(0, str(ROOT / "packages" / pkg / "src"))

# master-archive persistent archive
from models import PersistentArchive
pa_db = DBDIR / "archive.db"
pa = PersistentArchive(db_path=str(pa_db))
pa.store_artifact({"id": "demo-1", "type": "takeoff", "creator": "demo", "rating": 4.5})
print("archive.db:", pa_db, "->", pa.get_artifact("demo-1")["id"])

# bot-evolution
import importlib.util
specb = importlib.util.spec_from_file_location("bot_storage", ROOT / "packages" / "bot-evolution" / "src" / "storage.py")
bot_mod = importlib.util.module_from_spec(specb)
specb.loader.exec_module(bot_mod)
bs_db = DBDIR / "bot_evolution.db"
bs = bot_mod.BotStorage(db_path=str(bs_db))
bs.set("demo_key", {"hello": "world"})
print("bot_evolution.db:", bs_db, "->", bs.get("demo_key"))

# swarm-coordination
# reload module under different name to avoid collision
import importlib.util
spec = importlib.util.spec_from_file_location("swarm_storage", ROOT / "packages" / "swarm-coordination" / "src" / "storage.py")
sw_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sw_mod)
ss_db = DBDIR / "swarm.db"
ss = sw_mod.SwarmStorage(db_path=str(ss_db))
ss.set("demo_key", {"swarm": True})
print("swarm.db:", ss_db, "->", ss.get("demo_key"))

# feedback-loop
spec2 = importlib.util.spec_from_file_location("feedback_storage", ROOT / "packages" / "feedback-loop" / "src" / "storage.py")
fb_mod = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(fb_mod)
fb_db = DBDIR / "feedback.db"
fb = fb_mod.FeedbackStorage(db_path=str(fb_db))
fb.set("demo_key", {"feedback": True})
print("feedback.db:", fb_db, "->", fb.get("demo_key"))

# bot-evolution kv via sqlite already created; also create opentakeoff.db default
print("DB files created in", DBDIR)
for f in sorted(DBDIR.iterdir()):
    print(" ", f.name, f.stat().st_size, "bytes")