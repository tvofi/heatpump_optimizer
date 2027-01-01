#!/usr/bin/env python3
"""D3-s1 round 13: which surviving solver mutants change a delivered plan, and by how much.

METRIC  per mutant: cells (of CELLS) where the solved plan differs from the unmutated one (power and
        hot-water schedules, 1e-6 kW), with the largest change of predicted_cost in per cent.
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/plan_effects.py INV.json IDS [--jobs N]
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux, 4 cores
HOOKS   optimizer:HeatPumpOptimizer.optimize through tests/golden.py:capture, the mutated line of
        optimizer.py or dhw_planner.py swapped in memory.
PERTURB the mutant. Null control: recompiled original code in every cell (RESULT null_cells_moved=0).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, contextlib, io, json, sys, tempfile, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "tests", "custom_components"]
from fork_drive import Mutator
import golden as G
C = {"opt_overrides": {"clamp_planned_levels": True}}
CELLS = {
    "on_off_dhw": dict(C), "on_off_dhw_extreme": dict(C, price_profile="winter_extreme"),
    "on_off_dhw_two_zone": dict(C, two_zone=True), "on_off_dhw_flat": dict(C, price_profile="flat"),
    "on_off_dhw_shoulder": dict(C, price_profile="shoulder", weather_profile="shoulder"),
    "modulating_dhw": {}, "modulating_dhw_extreme": dict(price_profile="winter_extreme"),
    "modulating_two_zone": dict(two_zone=True),
}


def solve(cell):
    with contextlib.redirect_stdout(io.StringIO()):
        p = G.capture("d3s1_" + cell, CELLS[cell])
    return dict(p=p["power_schedule"], d=p["dhw_power_schedule"], c=p["predicted_cost"])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inv"); ap.add_argument("ids"); ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args(); inv = json.load(open(a.inv)); ids = [int(x) for x in a.ids.split(",")]; mu = Mutator(); tmp = tempfile.mkdtemp()
    solve("modulating_dhw"); base = {}; live = mu.live()
    def arm(i, cell, out):
        try:
            if i is not None:
                s = inv[abs(i)]; why = mu.apply(s["file"], s["line"], s["new"] if i >= 0 else None, live)
                assert why is None, why
            r = solve(cell)
        except Exception as e:
            r = dict(e=f"{type(e).__name__}: {e}"[:160])
        json.dump(r, open(out, "w")); os._exit(0)
    jobs = [(None, c) for c in CELLS] + [(-ids[0], c) for c in CELLS] + [(i, c) for i in ids for c in CELLS]
    run, res = {}, {}
    while jobs or run:
        while jobs and len(run) < a.jobs:
            i, c = jobs.pop(0); f = f"{tmp}/{i}_{c}"; pid = os.fork()
            if not pid: arm(i, c, f)
            run[pid] = (i, c, f)
        pid, _ = os.wait(); i, c, f = run.pop(pid); res[i, c] = json.load(open(f))
    bad = [c for c in CELLS if "e" in res[None, c]]
    if bad: sys.exit(f"REFUSED: the unmutated solve raises in {bad}: {res[None, bad[0]]}")
    def moved(x, y):
        if "e" in y: return True
        return any(len(x[k]) != len(y[k]) or any(abs(u - v) > 1e-6 for u, v in zip(x[k], y[k])) for k in "pd")
    print(f"RESULT null_cells_moved={sum(moved(res[None, c], res[-ids[0], c]) for c in CELLS)} of {len(CELLS)}")
    for i in ids:
        s = inv[i]; mv = [c for c in CELLS if moved(res[None, c], res[i, c])]
        er = {res[i, c]["e"][:70] for c in mv if "e" in res[i, c]}
        dc = max((abs(res[i, c]["c"] / res[None, c]["c"] - 1) * 100 for c in mv if "e" not in res[i, c]), default=0.0)
        print(f"RESULT cells_moved_{i}={len(mv)} of {len(CELLS)}, cost change up to {dc:.2f} %, raises {sorted(er)}  {os.path.basename(s['file'])}:{s['line']} {s['new'].strip()[:80]}  {mv}", flush=True)
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


main()
