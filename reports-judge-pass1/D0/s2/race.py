"""D0.M4 / D0.M5 grid race (round 13, D0-s2).

METRIC gap_pct = 100*(V_prod - V_best)/|V_prod|, V = objective_value + ranked hot-water breach of a whole
  `HeatPumpOptimizer.optimize` (what production's `_better_objective` ranks by); V_best = min over prod and
  arms `seeds` (production's candidates plus 6 structured seeds) and `hop` (production's candidates plus the best
  plan so far and 2 seeded hour-block swaps of it, ftol 1e-9). Same objective, bounds and inputs.
COMMAND (from the export root, PYTHONPATH=tests/hastub):
  python3 dev/audit/rounds/round13/D0/s2/race.py --cells winter_typical/winter_cold/two-zone/dhw/wood/24h
  python3 dev/audit/rounds/round13/D0/s2/race.py --set winter|flat|coord|all --shard I/N --out FILE   (resumable)
INSTRUMENTED heatpump_optimizer.optimizer:_multi_start_minimize
PERTURBATION --perturb noseeds: the arms add no seed and keep production's ftol; every gap must read 0.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894  MACHINE cloud container, 4 vCPU x86_64, Linux 6.18
EXPECTED per cell in REPORT.md, tolerance ±0.05 pct-points (BLAS).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, subprocess, sys, time  # noqa: E401,E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import racelib as R  # noqa: E402


def universe(which):
    if which == "all":
        return universe("winter") + universe("flat") + universe("coord")
    if which == "coord":
        return [f"coord/{c}/{p}" for c in R.COORDS for p in (*R.WINTER, "flat")]
    grid = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d0-grid"], capture_output=True, text=True,
                          check=True).stdout.split()
    return [c for c in grid if c.split("/")[0] in (R.WINTER if which == "winter" else ("flat",))]


def race(cell, perturb=""):
    arms = {}

    def arm(name, seeds, ftol):
        if perturb == "noseeds":
            seeds, ftol = (), None
        opt, inp = R.problem(cell)
        r, cpu, calls = R.run(opt, inp, seeds, ftol)
        arms[name] = R.row(opt, inp, r, cpu)
        arms[name]["calls"] = calls
        return r, inp, opt.model.params.max_electrical_power
    r, inp, pmax = arm("prod", (), None)
    p = np.asarray(inp.forecast.prices, float)
    s, _ = R.plan_of(r)
    arm("seeds", R.structured(p, r.baseline_power_schedule, s, pmax), None)
    best = min(arms, key=lambda a: arms[a]["V"])
    arm("hop", R.hops(np.array(arms[best]["s"]), p, pmax, cell), 1e-9)
    best = min(arms, key=lambda a: arms[a]["V"])
    vp, vb = arms["prod"]["V"], arms[best]["V"]
    return dict(cell=cell, gap_pct=100 * (vp - vb) / max(abs(vp), 1e-9), gap=vp - vb, best=best, arms=arms)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells"); ap.add_argument("--set"); ap.add_argument("--shard", default="0/1")
    ap.add_argument("--out"); ap.add_argument("--perturb", default="")
    a = ap.parse_args()
    t0 = (time.process_time(), time.thread_time())
    cells = a.cells.split(",") if a.cells else universe(a.set)
    if not a.cells:
        i, n = map(int, a.shard.split("/"))
        cells = [cells[j] for j in np.random.default_rng(0).permutation(len(cells))][i::n]
    done = set()
    if a.out and os.path.exists(a.out):
        done = {json.loads(x)["cell"] for x in open(a.out) if x.endswith("\n")}
    for c in cells:
        if c in done:
            continue
        try:
            r = race(c, a.perturb)
            print(f"RESULT gap_pct[{c}]={r['gap_pct']:.4f} pct best={r['best']} V={r['arms']['prod']['V']:.3f}", flush=True)
        except Exception as e:  # noqa: BLE001
            r = dict(cell=c, error=f"{type(e).__name__}: {e}")
            print("ERROR", c, r["error"], flush=True)
        if a.out:
            with open(a.out, "a") as f:
                f.write(json.dumps(r) + "\n")
    R.footer(t0)


if __name__ == "__main__":
    main()
