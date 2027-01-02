#!/usr/bin/env python3
"""The golden scenarios solved at one tree: what the plan is worth to the solve itself, what it costs, and how far its tank ends under what was asked.

  PYTHONPATH=tests:tests/hastub python3 golden_read.py OUT.jsonl        from the root of a tree
  python3 golden_read.py --against BASE.jsonl HEAD.jsonl
"""
import json
import os
import sys

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub"]
import numpy as np  # noqa: E402


def solved(path):
    import golden
    from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp
    from profiles import solve_inputs
    gaps = getattr(dc, "hot_water_gaps", None) or dp.hot_water_gaps
    owed = getattr(dc, "owed_gaps", None) or dp.owed_gaps
    with open(path, "w") as out:
        for name, over in golden.SCENARIOS.items():
            b = golden.make(**over)
            try:
                r = b["optimizer"].optimize(inputs=solve_inputs(
                    initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"],
                    solar_radiation=b["solar"], start_time=golden.START))
            except Exception as err:  # noqa: BLE001  a scenario with inputs of its own
                out.write(json.dumps(dict(name=name, skipped=f"{type(err).__name__}: {err}"[:160])) + "\n")
                continue
            need = r._dhw_requirement
            tank = np.asarray(r.dhw_temp_trajectory, dtype=float)
            d = np.asarray(r.dhw_power_schedule, dtype=float)
            p = np.asarray(b["prices"], dtype=float)[:d.size]
            served = need is not None and np.size(need) and tank.size
            ranked = getattr(r, "_ranked_dhw_breach_cost", None)
            out.write(json.dumps(dict(
                name=name, V=float(r.objective_value) + float(r.dhw_breach_cost if ranked is None else ranked), bill=float(r.predicted_cost), water=float((d * p).sum() * .25) if d.size else 0.0,
                water_kwh=float(d.sum() * .25), missed=float(np.maximum(gaps(need, tank), 0.0).sum()) if served else 0.0, owed=float(np.maximum(owed(need, tank), 0.0).sum()) if served else 0.0,
                end=float(tank[-1]) if tank.size else 0.0, hottest=float(tank.max()) if tank.size else 0.0)) + "\n")


def against(base, head):
    old, new = ({r["name"]: r for r in map(json.loads, open(f))} for f in (base, head))
    for name, a in old.items():
        b = new[name]
        if "skipped" in a or "skipped" in b:
            print(f"{name}: {a.get('skipped')} | {b.get('skipped')}")
            continue
        if max(abs(a[k] - b[k]) for k in a if k != "name") < 1e-6:
            continue
        flag = " <- dearer to the solve" if b["V"] > a["V"] + 0.01 else ""
        flag += " <- misses more" if b["missed"] > a["missed"] + 1e-3 else ""
        print(f"{name:28s} " + "; ".join(f"{k} {a[k]:.3f} -> {b[k]:.3f}" for k in a if k != "name") + flag)
    print(f"RESULT scenarios={len(old)}")


if __name__ == "__main__":
    if sys.argv[1] == "--against":
        against(*sys.argv[2:4])
    else:
        solved(sys.argv[1])
