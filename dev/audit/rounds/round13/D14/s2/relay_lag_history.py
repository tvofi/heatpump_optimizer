#!/usr/bin/env python3
"""D14.M3/M4 N-relay-handoff-starvation from main's own history.
Metric: minutes from a handoff tip's commit to the first commit that carries it, per merge on the
baseline's history whose subject names handoff/<topic>; late = above the detector's own --limit.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/relay_lag_history.py [SINCE]
Hooks: dev/audit/rca/relay_handoff_lag.py:lags and late, on a scratch bare repository whose refs are rebuilt
from the merges (handoff/<topic> = the merged parent, fix/<topic> = the merge commit). Origin is not read.
Null control: each handoff tip used as its own head reads 0 late. Perturbation: limit 0 minutes: late rises.
Limit: a topic merged by another route, or never merged, is not in this history.
Baseline 9b111749abb5; commit times, contention-immune.
"""
import inspect, os, re, subprocess, sys, tempfile
sys.path.insert(0, "dev/audit/rca"); import relay_handoff_lag as H
since = sys.argv[1] if len(sys.argv) > 1 else "2026-12-20"
g = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout
rows = [l.split("\t") for l in g("log", "--merges", f"--since={since}", "--format=%H\t%P\t%s", "HEAD").splitlines()]
got = {}
for h, ps, s in rows:
    m = re.search(r"handoff/([A-Za-z0-9._-]+)", s); ps = ps.split()
    if m and len(ps) == 2 and m[1] not in got: got[m[1]] = (ps[1], h)
odb = os.path.abspath(g("rev-parse", "--git-path", "objects").strip())
def read(null):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init", "-q", "--bare", d], check=True); open(d + "/objects/info/alternates", "w").write(odb + "\n")
        up = "".join(f"create refs/remotes/origin/handoff/{t} {a}\ncreate refs/remotes/origin/fix/{t} {a if null else b}\n" for t, (a, b) in got.items())
        subprocess.run(["git", "-C", d, "update-ref", "--stdin"], input=up, text=True, check=True); return H.lags(d)
lim = next((int(x) for x in re.findall(r'"--limit".*?default=(\d+)', inspect.getsource(H))), 30)
R, N = read(False), read(True); lag = sorted(r[2] for r in R if r[2] is not None)
n = lambda rs, l: sum(r[2] is not None and r[2] > l for r in rs)
for r in sorted((r for r in R if r[2] is not None), key=lambda r: -r[2])[:8]: print("LAG", r[0], r[1], round(r[2], 1), "min")
print(f"RESULT handoffs={len(R)} count\nRESULT median_lag={lag[len(lag)//2] if lag else None} min\nRESULT max_lag={lag[-1] if lag else None} min\nRESULT limit={lim} min\nRESULT late={n(R, lim)} count\nRESULT null_late={n(N, lim)} count\nRESULT perturbed_late={n(R, 0)} count")
