#!/usr/bin/env python3
"""Spike, never merged: every ci.yml run at the 26 replay heads, with title, event, times and each job's runner and steps.
   python3 capture2.py <heads.json of the first version> <out>   (needs gh; finished runs are cached in <out>.d)"""
import json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = "repos/tvofi/heatpump_optimizer"
HEADS, OUT = sys.argv[1:3]
def api(path):
    for k in range(5):
        p = subprocess.run(["gh", "api", f"{R}/{path}"], capture_output=True, text=True)
        if p.returncode == 0: return json.loads(p.stdout)
        time.sleep(1 + 2 * k)
    raise SystemExit(f"{path}: {p.stderr[:200]}")
def pages(path, key):
    out, n = [], 1
    while True:
        got = api(f"{path}{'&' if '?' in path else '?'}per_page=50&page={n}")[key]
        out += got
        if len(got) < 50: return out
        n += 1
def job(j):
    return {"name": j["name"], "status": j["status"], "conclusion": j["conclusion"], "attempt": j["run_attempt"], "id": j["id"],
            "start": j["started_at"], "end": j["completed_at"], "runner": bool(j.get("runner_id")),
            "steps": [[s["number"], s["name"], s["conclusion"] or s["status"], s["started_at"], s["completed_at"]] for s in j.get("steps") or []]}
def run(r):
    c = Path(OUT + ".d") / f"{r['id']}-{r['run_attempt']}.json"
    if c.exists(): return json.loads(c.read_text())
    v = {"id": r["id"], "title": r["display_title"], "event": r["event"], "status": r["status"], "conclusion": r["conclusion"],
         "attempt": r["run_attempt"], "created": r["created_at"], "jobs": [job(j) for j in pages(f"actions/runs/{r['id']}/jobs?filter=all", "jobs")]}
    c.parent.mkdir(exist_ok=True); c.write_text(json.dumps(v)); return v
D = json.load(open(HEADS))
want = {n: h for n, h in D["heads"].items() if int(n) in {5013, 5022, 5024, 5026, 4994, 4975, *D["healthy"]}}
def head(kv):
    n, h = kv
    return n, {k: h[k] for k in ("base", "head", "reaches_cc")}, pages(f"actions/workflows/ci.yml/runs?head_sha={h['head']}", "workflow_runs")
with ThreadPoolExecutor(8) as t:
    heads = list(t.map(head, want.items()))
    every = [r for *_, rs in heads for r in rs]
    done = dict(zip([r["id"] for r in every], t.map(run, every)))
out = {n: {**h, "runs": [done[r["id"]] for r in rs]} for n, h, rs in heads}
json.dump(out, open(OUT, "w"), separators=(",", ":"))
print(len(out), "heads", len(done), "runs", sum(len(r["jobs"]) for r in done.values()), "jobs")
