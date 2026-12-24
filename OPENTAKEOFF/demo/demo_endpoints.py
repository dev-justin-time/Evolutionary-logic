"""Demo: exercise package endpoints via FastAPI and record results."""

import os
import json
from pathlib import Path

import requests

BASE = os.getenv("OPENTAKEOFF_API", "http://localhost:8000")
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)


def call(method, path, payload=None):
    url = f"{BASE}{path}"
    try:
        if method == "GET":
            r = requests.get(url, timeout=30)
        else:
            r = requests.post(url, json=payload or {}, timeout=30)
        return r.status_code, (r.json() if r.headers.get("content-type", "").startswith("application/json") else r.text)
    except Exception as e:
        return 0, str(e)


def main():
    tests = [
        ("GET", "/health", None),
        ("GET", "/metrics", None),
        ("GET", "/logic-blocks", None),
        ("POST", "/logic-blocks/run", {"name": "PolygonIntersection", "args": {}}),
        ("POST", "/hardware/select", {"task": "inference"}),
        ("POST", "/formula/evaluate", {"formula": "2+3*4", "vars": {}}),
        ("GET", "/bim/quantities", None),
        ("GET", "/artifacts", None),
        ("POST", "/swarm/allocate", {"task": "demo", "agents": 2}),
        ("POST", "/feedback/anomaly", {"values": [1, 2, 3, 100]}),
        ("POST", "/bot/takeoff", {"project": "demo"}),
        ("POST", "/bot/estimate", {"project": "demo"}),
        ("POST", "/swarm/consensus", {"votes": [1, 2, 3]}),
        ("POST", "/feedback/monitor", {"events": []}),
        ("GET", "/marketplace/list", None),
        ("POST", "/memory/search", {"query": "demo"}),
        ("POST", "/evolution/step", {"state": {}}),
        ("POST", "/distillation/run", {"data": []}),
        ("POST", "/human-loop/submit", {"item": "demo"}),
        ("GET", "/rust-abilities", None),
        ("POST", "/competition/run", {"rounds": 1}),
        ("POST", "/swarm-agent/send", {"msg": "hi"}),
        ("GET", "/license/flags", None),
        ("GET", "/storage/status", None),
        ("POST", "/bot/rfi", {"q": "demo"}),
        ("POST", "/bot/scheduler", {"task": "demo"}),
        ("POST", "/rl/act", {"state": {}}),
        ("GET", "/auth/secret-key", None),
        ("POST", "/graphql/query", {"query": "{ health }"}),
        ("POST", "/kb/export", {"items": []}),
    ]
    results = []
    for method, path, payload in tests:
        status, body = call(method, path, payload)
        ok = 200 <= status < 300
        print(f"{'OK ' if ok else 'ERR'} {method} {path} -> {status}")
        results.append({"method": method, "path": path, "status": status, "ok": ok})
    with open(OUT / "endpoint_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    passed = sum(1 for r in results if r["ok"])
    print(f"\n{passed}/{len(results)} passed")


if __name__ == "__main__":
    main()