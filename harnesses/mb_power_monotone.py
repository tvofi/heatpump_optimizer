"""mb_power_monotone -- D2 M1 identity "more power never cools a store", every golden scenario.

Metric: for each tests/golden.py SCENARIOS entry, the published plan's own trajectory walk
(the ThermalModel.simulate_trajectory_with_dhw / simulate_trajectory call whose room and slab
arrays are bit-equal to the result's) is replayed with one input series raised; the metric is
min over (store, step > k) of (perturbed - unperturbed) temperature, K. The identity holds when
it is >= -TOL (TOL = 1e-12 K, also counted at 1e-9 K). Steps at or before the raised step must be
bit-identical (reported as pre_step_moved).
Count key: trajectories returned by the production walk (heatpump_optimizer.thermal_model.
ThermalModel.simulate_trajectory_with_dhw / simulate_trajectory -> simulate_step).
Channels: space power, DHW power (with_dhw walks), external (wood) heat kW. Raises: per step k
(every step for the plan base, every 4th for the swept bases) by +1e-4 kW, +0.5 kW and to the
nameplate (p_max), and globally by the same; clipped at p_max for the power channels (an
"unclipped" global +p_max arm is also run). Bases (operating points): the plan's own schedule,
all-zero, and constant 0.5*p_max (space/DHW).
Stores: room, slab, upper, lower, buffer, dhw, wood (those the walk returns).

Command (repo root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/mb_power_monotone.py [scenario ...]
   --perturb   : in-memory perturbation self-test (see PERTURBATION below), must report violations.
Expected: RESULT power_monotone_violations_total=0 (tolerance 1e-12 K) at baseline; > 0 with --perturb.
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: 4-core linux sandbox, Python 3.
PERTURBATION (--perturb): heatpump_optimizer.thermal_model.heat_per_cop_kw is swapped in memory
for one that returns P * (1 - 0.6 * P / p_max) (a part-load law whose heat falls with power past
p_max/1.2): more power then delivers less heat, so the identity must fail.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402

import mb_common as c  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

TOL = 1e-12
TOL2 = 1e-9
DELTAS = (1e-4, 0.5, "max")


def raised(base, k, d, p_max, clip=True):
    out = np.array(base, dtype=float, copy=True)
    sl = slice(None) if k is None else slice(k, k + 1)
    if d == "max":
        out[sl] = np.maximum(out[sl], p_max) if clip else out[sl] + p_max
    else:
        out[sl] = out[sl] + d
        if clip:
            out[sl] = np.minimum(out[sl], np.maximum(p_max, np.asarray(base, float)[sl]))
    return out


def compare(b, p, k):
    """worst diff after step k, and whether any store moved at or before step k."""
    worst = np.inf
    where = None
    pre = False
    for store in b:
        bb, pp = np.asarray(b[store], float), np.asarray(p[store], float)
        lo = 0 if k is None else k + 1
        if k is not None and not np.array_equal(bb[:lo], pp[:lo]):
            pre = True
        diff = pp[lo:] - bb[lo:]
        if diff.size:
            i = int(np.argmin(diff))
            if diff[i] < worst:
                worst, where = float(diff[i]), (store, lo + i)
    return worst, where, pre


def run_scenario(name):
    s = c.solve(name)
    walk = s["walk"]
    p = walk["model"].params
    p_max = float(p.max_electrical_power)
    space0, dhw0 = c.walk_inputs(walk)
    n = len(space0)
    w = walk["kwargs"]["weather"]
    ext0 = np.zeros(n) if w.external_heat_kw is None else np.asarray(w.external_heat_kw, float)
    stats = dict(cases=0, viol=0, viol2=0, worst=np.inf, where=None, pre=0, stores=None)

    bases = [("plan", space0, dhw0, 1)]
    bases.append(("zero", np.zeros(n), None if dhw0 is None else np.zeros(n), 4))
    bases.append(("half", np.full(n, 0.5 * p_max), None if dhw0 is None else np.full(n, 0.5 * p_max), 4))
    for bname, sb, db, stride in bases:
        base_traj = c.replay(walk, space=sb, dhw=db)
        stats["stores"] = sorted(base_traj)
        channels = [("space", sb)]
        if db is not None:
            channels.append(("dhw", db))
        channels.append(("ext", ext0))
        for ch, series in channels:
            ks = list(range(0, n, stride)) + [None]
            for k in ks:
                for d in DELTAS:
                    if ch == "ext":
                        new = raised(series, k, 8.0 if d == "max" else d, np.inf, clip=False)
                    else:
                        new = raised(series, k, d, p_max, clip=True)
                    if np.array_equal(new, series):
                        continue
                    kw = dict(space=sb, dhw=db)
                    if ch == "space":
                        kw["space"] = new
                    elif ch == "dhw":
                        kw["dhw"] = new
                    else:
                        kw["ext"] = new
                    pt = c.replay(walk, **kw)
                    worst, where, pre = compare(base_traj, pt, k)
                    stats["cases"] += 1
                    stats["pre"] += int(pre)
                    if worst < -TOL:
                        stats["viol"] += 1
                        if stats.get("first") is None:
                            stats["first"] = (bname, ch, k, d, worst, where)
                    if worst < -TOL2:
                        stats["viol2"] += 1
                    if worst < stats["worst"]:
                        stats["worst"], stats["where"] = worst, (bname, ch, k, d, where)
            if ch != "ext":
                # unclipped global raise past the nameplate (outside the operating envelope)
                new = raised(series, None, "max", p_max, clip=False)
                kw = dict(space=sb, dhw=db)
                kw[ch] = new
                pt = c.replay(walk, **kw)
                worst, where, _ = compare(base_traj, pt, None)
                stats.setdefault("beyond_worst", np.inf)
                stats["beyond_worst"] = min(stats["beyond_worst"], worst)
    return s, stats


def perturbed_heat_per_cop(params, electrical_power):
    pm = params.max_electrical_power
    return electrical_power * (1.0 - 0.6 * electrical_power / pm)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    perturb = "--perturb" in sys.argv
    names = args or list(golden.SCENARIOS)
    orig = tm.heat_per_cop_kw
    if perturb:
        tm.heat_per_cop_kw = perturbed_heat_per_cop
    total = total2 = cases = 0
    try:
        for name in names:
            _s, st = run_scenario(name)
            total += st["viol"]
            total2 += st["viol2"]
            cases += st["cases"]
            print(f"RESULT power_monotone_min_diff[{name}]={st['worst']:.3e} K "
                  f"cases={st['cases']} violations={st['viol']} viol_1e-9={st['viol2']} "
                  f"pre_step_moved={st['pre']} stores={','.join(st['stores'])} "
                  f"beyond_nameplate_min_diff={st.get('beyond_worst', float('nan')):.3e} "
                  f"worst_at={st['where']} first_violation={st.get('first')}", flush=True)
    finally:
        tm.heat_per_cop_kw = orig
    print(f"RESULT power_monotone_cases_total={cases}")
    print(f"RESULT power_monotone_violations_total={total}")
    print(f"RESULT power_monotone_violations_1e-9_total={total2}")
    c.tail()


if __name__ == "__main__":
    main()
