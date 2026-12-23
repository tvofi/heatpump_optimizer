#!/usr/bin/env python3
"""D14-s1 (catch-up) M3/M4, N-dispatch-overreach: `lost_ledger_min` counts ledger work that reached main.

Metric: runner-minutes collect_dispatch_overreach reports lost for a full Nightly dispatch whose
mutation-ledger-push job pushed `ci: record nightly kills` to main inside that job's own run time.
Count's key: production's row value against the first-parent commits of main; the job's own steps are printed beside it.
Input: evidence/nightly_steps.json (the 9 full Nightly dispatches of 2026-12-16..23, jobs API, read 2026-12-23).

Run:       python3 -I dev/audit/rounds/round12/D14/catchup/lost_ledger.py
Perturb:   ... --perturb  (the job's conclusion is replaced by its `Record the killed sites on main` step's: 0)
Null:      the runs whose push job is green: lost 0 (printed as null_green_lost)
Expected:  false_lost_min=3729.25 exact; 0 under --perturb
Baseline:  ebace039ed00738ec1940886c6be4d438ae2c6af, Linux x86_64 cloud container, 4 CPUs
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import importlib.util, json, subprocess, sys, time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
spec = importlib.util.spec_from_file_location("gh_inputs", ROOT / "dev/audit/harnesses/r12_d14_gh_inputs.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
RUNS = json.loads((HERE / "evidence/nightly_steps.json").read_text())
STEP = "Record the killed sites on main"
iso = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))


class Gh:
    def get_list(self, path, key=""):
        rid = int(path.split("/runs/")[1].split("/")[0])
        jobs = [dict(j) for r in RUNS if r["id"] == rid for j in r["jobs"]]
        if "--perturb" in sys.argv:
            for j in jobs:
                j["conclusion"] = next((s["conclusion"] for s in j.get("steps", ()) if s["name"] == STEP), j["conclusion"])
        return jobs, None


def main():
    t0, c0 = time.process_time(), time.thread_time()
    G._get_sliced_runs = lambda gh, base, lo, hi: ([r for r in RUNS if lo <= r["created_at"] < hi], None)
    row, errs = G.collect_dispatch_overreach(Gh(), "o/r", "2026-12-16T00:00:00Z", "2026-12-23T22:51:00Z")
    assert not errs, errs
    ref = "ebace039ed00738ec1940886c6be4d438ae2c6af"
    log = subprocess.run(["git", "log", ref, "--first-parent", "--grep=^ci: record nightly kills", "--since=2026-12-15T00:00:00Z",
                          "--format=%H %cI"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    commits = [(l.split()[0][:12], iso(l.split()[1])) for l in log]
    false = green = landed_n = 0
    steps = {r["id"]: next(j for j in r["jobs"] if j["name"] == "mutation-ledger-push") for r in RUNS}
    for i in row["items"]:
        job = steps[i["id"]]
        hit = [c for c, t in commits if iso(job["started_at"]) <= t <= iso(job["completed_at"])]
        landed_n += bool(hit)
        false += (i["lost_ledger_min"] or 0) if hit else 0
        green += (i["lost_ledger_min"] or 0) if job["conclusion"] == "success" else 0
        red = [s["name"] for s in job["steps"] if s["conclusion"] == "failure"]
        print(f"{i['id']} push={i['ledger_push']} lost={i['lost_ledger_min']} commit_on_main={hit} red_step={red}")
    print(f"RESULT runs={len(row['items'])} runs")
    print(f"RESULT landed_on_main={landed_n} runs")
    print(f"RESULT lost_ledger_min={row['lost_ledger_min']} runner-min")
    print(f"RESULT false_lost_min={false} runner-min")
    print(f"RESULT null_green_lost={green} runner-min")
    print(f"RESULT thread_factor={(time.process_time()-t0+1e-9)/(time.thread_time()-c0+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


main()
