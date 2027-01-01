#!/usr/bin/env python3
"""metric: hub_solve_writes reading and seconds with Engine._fits as shipped and with it keeping every value
command: python3 dev/audit/rounds/round13/D6/s5/hub_nofilter.py --out <results.jsonl>
expected: shipped reads 0; every_value is killed out of memory near 13.6 GB after about 50 minutes on 15 GB; seconds provisional; an arm already in --out is skipped
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, linux x86_64
Hooks tools/audit/archscore/metrics/common.py:Engine._fits (ABOUT.md line 239)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--arm"); ap.add_argument("--tree", default=str(ROOT), help="tree to read; one without macOS ._*.py sidecars"); a = ap.parse_args()
if a.arm:
    import resource, time; sys.path.insert(0, str(ROOT / "tools/audit"))
    from archscore import vector as V
    from archscore.metrics import common as C
    if a.arm == "every_value": C.Engine._fits = lambda self, node, param, roles: roles
    t = time.time(); v = V.measure(Path(a.tree), {"hub_solve_writes"})
    print(json.dumps({"arm": a.arm, "reading": v, "seconds": round(time.time() - t, 1), "cpu": round(time.process_time(), 1),
                      "thread_factor": round(time.process_time() / time.thread_time(), 2), "load1": os.getloadavg()[0],
                      "rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}, sort_keys=True))
else:
    out = Path(a.out); done = {json.loads(l)["arm"] for l in out.read_text().splitlines()} if out.exists() else set()
    for arm in ("shipped", "every_value"):
        if arm in done: continue
        import time; t0 = time.time(); peak = 0
        r = subprocess.Popen([sys.executable, "-B", __file__, "--out", a.out, "--arm", arm, "--tree", a.tree], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        while r.poll() is None:
            time.sleep(5 if time.time() - t0 < 60 else 60)
            try: peak = max(peak, int(open(f"/proc/{r.pid}/status").read().split("VmRSS:")[1].split()[0]) // 1024)
            except (OSError, IndexError): break
            if time.time() - t0 > 60: print(f"{arm} {time.time() - t0:.0f} s rss {peak} MB", flush=True)
        r.stdout, r.stderr = r.communicate()
        if r.returncode: print(arm, "FAILED", r.returncode, f"after {time.time() - t0:.0f} s, peak rss {peak} MB", r.stderr[-500:], flush=True); continue
        with out.open("a") as fp: fp.write(r.stdout.splitlines()[-1] + "\n")
        print("RESULT", arm, r.stdout.splitlines()[-1][:600], flush=True)
