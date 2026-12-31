"""D0.M4 / D0.M5: solver optimality race over every grid cell of seat D0-s3.

Metric: gap = J(shipped space plan) - J(best feasible challenger), both on the
  shipped call's own true objective with the shipped hot-water plan fixed, both
  committed through production's `_commit_runs`; positive = production dearer.
Hooks: heatpump_optimizer.optimizer:_multi_start_minimize (and _commit_runs).
Perturbation: `--drop-starts` cuts production's candidate list to its first
  start; the summed gap must go UP.
Null control: the same cells at price profile `flat` (levels of the same grid).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/race.py
  [--out FILE] [--jobs 4] [--filter SUBSTR] [--drop-starts] [--shard K/N]
Expected: see results/race_summary.txt. Tolerance +-0.2 pct points (BLAS build).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud box.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import argparse, json, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import d0s3_lib as L

PRICES = ("summer_typical", "summer_negative", "shoulder", "flat")

def universe():
    out = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d0-grid"], capture_output=True, text=True, check=True).stdout
    return [c for c in out.split() if c.split("/")[0] in PRICES] + [f"coord/{n}/{p}" for n in L.COORD_NAMES for p in PRICES]

def shipped_call(calls, power):
    """The captured call whose committed plan is the published one, and the distance."""
    p = np.asarray(power, dtype=float)
    best = None
    for c in calls:
        if c.commit is None or len(c.commit["out"]) != len(p):
            continue
        d = float(np.max(np.abs(c.commit["out"] - p)))
        if best is None or d <= best[1]:
            best = (c, d)
    return best

def one(args):
    name, drop = args
    t0 = time.process_time(); w0 = time.thread_time()
    try:
        inp = None
        if name.startswith("coord/"):
            opt, inp = L.coord_record(*name.split("/")[1:]); b = dict(optimizer=opt)
        else:
            b = L.build(name)
        if drop:
            orig = L.ORIG_MS
            def cut(objective, candidates, *a, **k):
                return orig(objective, list(candidates)[:1], *a, **k)
            L.ORIG_MS = cut
            try:
                r, calls, cpu, binding = L.solve(b, inputs=inp)
            finally:
                L.ORIG_MS = orig
        else:
            r, calls, cpu, binding = L.solve(b, inputs=inp)
        hit = shipped_call(calls, r.power_schedule)
        if hit is None:
            return dict(cell=name, error="no committed call")
        call, dist = hit
        race = L.race_call(call, binding=bool(binding))
        if dist > 1e-6:  # the all-off arm shipped, not a descended call: score the published plan itself
            race.prod_x = np.asarray(r.power_schedule, dtype=float)
            race.prod = float(call.commit["out_scope"][1](race.prod_x, *call.args))
        n = len(call.bounds)
        ox = L.run_ms(call, [np.zeros(n)]).x
        x, s = L.committed(call, ox); race.arms["off_only"] = (s, x)
        x, s = L.committed(call, np.zeros(n)); race.arms["off_raw"] = (s, x)
        pb = L.comfort_breach(call, race.prod_x)
        feas = {}
        for k, (s, x) in race.arms.items():
            if not np.isfinite(s):
                continue
            cb = L.comfort_breach(call, x)
            feas[k] = (s, x, cb, cb[0] <= pb[0] + 0.05 and cb[1] <= pb[1] + 0.05)
        ok = {k: v for k, v in feas.items() if v[3]}
        bk = min(ok, key=lambda k: ok[k][0]) if ok else None
        out = dict(cell=name, status=r.status, prod=race.prod, dist=dist, ncalls=len(calls), nstarts=len(call.candidates),
                   binding=binding, cost=float(r.predicted_cost), dhw_cost=float(r.dhw_heating_cost or 0.0),
                   energy=L.energy_cost(call, race.prod_x), breach=pb,
                   arms={k: float(v[0]) for k, v in race.arms.items()}, infeasible=[k for k in feas if k not in ok],
                   solve_cpu=cpu, tf=(time.process_time() - t0) / max(1e-9, time.thread_time() - w0))
        if bk:
            s, x, cb, _ = ok[bk]
            out.update(best=bk, gap=race.prod - s, best_breach=cb, best_energy=L.energy_cost(call, x),
                       step0=(float(race.prod_x[0]), float(x[0])), l1=float(np.sum(np.abs(x - race.prod_x)) * 0.25))
            if race.prod - s > 1e-3 * max(1.0, abs(race.prod)):
                out["x"] = [round(float(v), 4) for v in x]; out["px"] = [round(float(v), 4) for v in race.prod_x]
        return out
    except Exception as e:  # noqa: BLE001 - a cell that cannot run is reported by name
        return dict(cell=name, error=f"{type(e).__name__}: {e}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "results", "race.jsonl")); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--filter", default=""); ap.add_argument("--drop-starts", action="store_true"); ap.add_argument("--shard", default="0/1")
    a = ap.parse_args()
    k, n = map(int, a.shard.split("/"))
    cells = [c for c in universe() if a.filter in c][k::n]
    done = set()
    if os.path.exists(a.out):
        done = {json.loads(l)["cell"] for l in open(a.out)}
    todo = sorted((c for c in cells if c not in done), key=lambda c: -int(c.split("/")[5][:-1]) if c.count("/") == 5 else -99)
    with ProcessPoolExecutor(a.jobs) as ex, open(a.out, "a") as f:
        for fu in as_completed([ex.submit(one, (c, a.drop_starts)) for c in todo]):
            f.write(json.dumps(fu.result()) + "\n"); f.flush()
    rows = [json.loads(l) for l in open(a.out)]
    good = [r for r in rows if "gap" in r]
    print(f"RESULT cells={len(rows)} count\nRESULT errors={len(rows) - len(good)} count")
    print(f"RESULT gap_sum={sum(max(0.0, r['gap']) for r in good):.4f} objective-units")
    print(f"RESULT thread_factor={max((r['tf'] for r in good), default=0):.3f} ratio\nRESULT load1={L.load1():.2f} load\nRESULT swapins={L.swapins()} count")
