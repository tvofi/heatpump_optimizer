#!/usr/bin/env python3
"""Whole solves of the finders' own grid of houses (round 13, D0), read at one tree and compared with another's.

  FIND=<folder with the finders' files> python3 cells_read.py OUT.jsonl CELL[,CELL]        named houses
  FIND=<folder with the finders' files> python3 cells_read.py OUT.jsonl --draw N SEED      N of the 600 winter houses with hot water
  python3 cells_read.py --against BASE.jsonl HEAD.jsonl

Per house: the solve's own objective with its priced hot-water shortfall (V), the bill, the two parts of it, what the plan leaves in the rooms, the
slab, the buffer and the tank at the day's end, and the degree hours outside the band.
"""
import json
import os
import sys
import time

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", os.path.dirname(os.path.abspath(__file__))]
import numpy as np  # noqa: E402


def solved(cells, path):
    import finders as f
    sys.path.insert(0, os.path.join(f.FIND, "seats/D0-s2"))
    import race
    import racelib as lib
    if cells[0] == "--draw":
        every = [c for c in race.universe("winter") if c.split("/")[3] == "dhw"]
        cells = [every[i] for i in np.random.default_rng(int(cells[2])).permutation(len(every))[:int(cells[1])]]
    with open(path, "w") as out:
        for cell in cells:
            began = time.process_time()
            opt, inp = lib.problem(cell)
            r = opt.optimize(inputs=inp)
            s, d = lib.plan_of(r)
            p = np.asarray(inp.forecast.prices, dtype=float)[:s.size]
            below, above = lib.comfort(opt, inp, r)
            two = opt.model.params.two_zone_enabled
            zones = [np.asarray(z, dtype=float) for z in ((r.upper_temp_trajectory, r.lower_temp_trajectory) if two else (r.room_temp_trajectory,))]
            tank = np.asarray(r.dhw_temp_trajectory, dtype=float)
            last = {k: float(np.asarray(getattr(r, k))[-1]) for k in dir(r) if k.endswith("_trajectory") and np.ndim(getattr(r, k)) and np.size(getattr(r, k))}
            out.write(json.dumps(dict(
                cell=cell, V=lib.value(r), breach=float(r.dhw_breach_cost), space=float((s * p).sum() * .25), water=float((d * p).sum() * .25), space_kwh=float(s.sum() * .25),
                water_kwh=float(d.sum() * .25), below=below, above=above, mean=float(np.mean([z.mean() for z in zones])), least=float(min(z.min() for z in zones)),
                tank_least=float(tank.min()), tank_mean=float(tank.mean()), last=last, s=s.round(3).tolist(), d=d.round(3).tolist(), cpu=time.process_time() - began)) + "\n")
            out.flush()


def against(base, head):
    old, new = ({r["cell"]: r for r in map(json.loads, open(f))} for f in (base, head))
    rows = [(old[c], new[c]) for c in old if c in new]
    rows.sort(key=lambda r: r[0]["V"] - r[1]["V"])
    for a, b in rows if len(rows) < 12 else rows[:8] + rows[-3:]:
        print(a["cell"])
        print("    " + "; ".join(f"{k} {a[k]:.3f} -> {b[k]:.3f}" for k in ("V", "breach", "space", "water", "space_kwh", "water_kwh", "below", "above", "mean", "least", "tank_least", "tank_mean", "cpu")))
        print("    at the end: " + "; ".join(f"{k[:-11]} {v:.2f} -> {b['last'][k]:.2f}" for k, v in a["last"].items() if k in b["last"]))
    for k in ("V", "space", "water", "below", "above", "mean", "tank_mean", "cpu"):
        d = np.array([b[k] - a[k] for a, b in rows])
        print(f"RESULT {k}: {np.mean([a[k] for a, _ in rows]):.4f} -> {np.mean([b[k] for _, b in rows]):.4f}, more in {int((d > 0.01).sum())}, less in {int((d < -0.01).sum())} of {len(rows)}, from {d.min():.3f} to {d.max():.3f}")
    print(f"RESULT bill: {np.mean([a['space'] + a['water'] for a, _ in rows]):.4f} -> {np.mean([b['space'] + b['water'] for _, b in rows]):.4f}")


if __name__ == "__main__":
    if sys.argv[1] == "--against":
        against(*sys.argv[2:4])
    else:
        solved(sys.argv[2].split(",") if sys.argv[2] != "--draw" else sys.argv[2:5], sys.argv[1])
