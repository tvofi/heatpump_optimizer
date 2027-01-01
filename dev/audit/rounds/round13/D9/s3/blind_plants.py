"""D9.M2: a 2x confined to a solve seam no stress scenario runs.

Metric: on a plant that runs such a seam, `work` = solver work (the larger of
evaluations and simulate step-equivalents) of one optimize() with the seam's call
executed twice, over the same solve with it single; `flag_if_sampled` = whether
tests/stress.py:work_drift_compare fires on that pair; `gate_hits` = executions of
the seam over the gate's whole sweep_combinations(), read from seam_2x.json (the
output of seam_2x.py --out). gate_hits=0 with work>=1.8 is a 2x the gate passes.
Key of the count: the callee's execution at the seam's file:line.

Command (from the export root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/blind_plants.py [--workers 2]
Expected: exact counts, load-immune; CPU columns are provisional.
Instrumented symbols: optimizer:_with_group_continuation, _multi_start_minimize,
_self_priced_descent, HeatPumpOptimizer.optimize._solve; stress:work_drift_compare.
Perturbation: --factor 1 gives work=1.000 and no flag for every pair (null).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux microVM.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import contextlib
import io
import json
import sys

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, p) for p in ("tests/hastub", "custom_components", "tests")]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seam_2x  # noqa: E402

_SLAB = {"group_id": "a", "label": "Ground", "emitter_share": 0.6, "emitter_kind": "slab",
         "slab_mass_kwh_per_k": 6.0, "slab_transfer_kw_per_k": 1.0}
_RADS = {"group_id": "b", "label": "Bedrooms", "emitter_share": 0.4, "comfort_day_c": 19.0,
         "comfort_night_c": 18.0, "comfort_min_c": 17.0, "comfort_max_c": 22.0}
_ZONES = {"zone_groups": [_SLAB, _RADS]}
_ZSTATE = {"zone_temperatures": (21.0, 19.0), "zone_slab_temperatures": (26.0, 19.0)}
_STORE = {"buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0}
_HOLD = {**_STORE, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve"}
_COIL = {**_STORE, "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0,
         "wood_furnace_enabled": True, "dhw_wood_coil_enabled": True, "mixing_valve_mode": "manual"}

PLANTS = {
    "winter/zones/space": dict(season="winter", dhw=False, config=_ZONES, state=_ZSTATE),
    "winter/zones/dhw": dict(season="winter", dhw=True, config=_ZONES, state=_ZSTATE),
    "shoulder/zones/space": dict(season="shoulder", dhw=False, config=_ZONES, state=_ZSTATE),
    "shoulder/zones/dhw": dict(season="shoulder", dhw=True, config=_ZONES, state=_ZSTATE),
    "flat/zones/dhw": dict(season="flat", dhw=True, config=_ZONES, state=_ZSTATE),
    "winter/hold": dict(season="winter", dhw=False, config=_HOLD, state={"buffer_tank_temperature": 32.0}),
    "shoulder/hold": dict(season="shoulder", dhw=False, config=_HOLD, state={"buffer_tank_temperature": 32.0}),
    "winter/all-pins-off": dict(season="winter", dhw=False, pin_off_steps=tuple(range(96))),
    "winter_extreme/pins-off": dict(season="winter_extreme", dhw=False, pin_off_steps=tuple(range(8, 72))),
    "winter/coil": dict(season="winter", dhw=True, config=_COIL,
                        state={"buffer_tank_temperature": 32.0, "wood_tank_temperature": 60.0}),
    "winter/start-price": dict(season="winter", two_zone=True, dhw=True, cycling=2.0),
}


def worker(spec):
    seam_2x.FACTOR = spec["factor"]
    every = seam_2x.seams()
    mine = [s for s in every if s["path"].endswith("/optimizer.py")]
    real = seam_2x._twice

    def chosen(fn, seam):
        if seam == spec["seam"]:
            return real(fn, seam)

        def once(*a, **k):
            seam_2x.HITS[seam] = seam_2x.HITS.get(seam, 0) + 1
            return fn(*a, **k)
        return once

    seam_2x._twice = chosen
    import stress
    plain = stress.sweep_combinations
    stress.sweep_combinations = lambda: [{**PLANTS[p], "label": p} for p in spec["labels"]]
    try:
        seam_2x.worker({"factor": spec["factor"], "arms": mine, "labels": spec["labels"]})
    finally:
        stress.sweep_combinations = plain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--factor", type=int, default=2)
    ap.add_argument("--plants", default="")
    args = ap.parse_args()
    if args.worker:
        return worker(json.loads(args.worker))
    with contextlib.redirect_stdout(io.StringIO()):
        import stress
    with open(os.path.join(HERE, "seam_2x.json")) as fh:
        gate = json.load(fh)
    blind = [s for s, r in gate.items() if r.get("hits") == 0]
    seam_2x.__file__ = os.path.abspath(__file__)  # run_shards re-launches THIS file
    names = [p for p in PLANTS if args.plants in p]
    base = seam_2x.run_shards(
        [(p, {"seam": None, "labels": [p], "factor": 1}) for p in names], args.workers)
    pairs = []
    for p in names:
        b = base[p][0]
        if "error" in b:
            print(f"RESULT plant[{p}]=ERROR {b['error'][-300:]!r}")
            continue
        row = b["rows"][p]
        ran = [s for s in blind if row["hits"].get(s)]
        print(f"RESULT plant[{p}] evals={row['evals']} simulate={row['simulate']} "
              f"cpu_ms={row['cpu']:.0f} unsampled_seams={len(ran)}", flush=True)
        pairs += [((p, s), {"seam": s, "labels": [p], "factor": args.factor}) for s in ran]
    got = seam_2x.run_shards(pairs, args.workers)
    missed = set()
    for (p, s), _ in pairs:
        g = got[p, s][0]
        if "error" in g:
            print(f"RESULT pair[{p} | {s}]=ERROR {g['error'][-300:]!r}")
            continue
        b, r = base[p][0]["rows"][p], g["rows"][p]
        work = max(r["evals"] / b["evals"], r["simulate"] / b["simulate"])
        v = stress.work_drift_compare({p: r["evals"]}, {p: r["simulate"]}, {p: r["objective"]}, {}, {p: b})
        flag = bool(v.over or v.sim_over)
        if flag:
            missed.add(s)
        print(f"RESULT pair[{p} | {s}] gate_hits={gate[s]['hits']} work={work:.3f} "
              f"cpu={r['cpu'] / b['cpu']:.2f} flag_if_sampled={int(flag)} "
              f"replanned={len(v.replanned)}", flush=True)
    print(f"RESULT unsampled_seams_where_a_2x_would_flag={len(missed)} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
