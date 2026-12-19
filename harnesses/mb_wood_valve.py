"""mb_wood_valve -- diagnoses the wood-tank inversions mb_power_monotone.py reports.

Metric: for the three wood scenarios (wood_two_tank, wood_two_tank_smart_write, wood_coil), the
published walk is replayed with the space power raised (per step k by +1e-4 / +0.5 kW / to p_max,
and globally to p_max; bases plan / zero / 0.5*p_max, as mb_power_monotone). For every case:
  wood_min_diff   = min_i (wood_perturbed[i] - wood_base[i]), K  (the store-level identity)
  stored_min_diff = min_i ((C_buf*T_buf + C_w*T_wood)_perturbed - (...)_base)[i], kWh
                    (the two tanks' stored heat over the same 0 C reference; C from
                    thermal_model.buffer_capacity / ThermalParameters.wood_tank_thermal_mass)
  region          = the wood_share region (thermal_model.wood_share, hooked) at the step where
                    the wood drop first appears, in the PERTURBED run: 1 wood>=curve,
                    2 hp>curve>wood (maximum-wood blend), 3 both at/below curve.
Prints counts of wood-inverting cases by region and whether the stored-heat sum ever falls.
--perturb: thermal_model.wood_share is replaced in memory by a law with no dependence on the HP
tank temperature (region 2 returns min(1, useful/span), region 3 returns the usable ramp alone);
the wood inversion count must fall (number moves).

Command (repo root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/mb_wood_valve.py [--perturb]
Expected at baseline: RESULT wood_inverting_cases>0, RESULT stored_heat_falls_cases=0 (tol 1e-9 kWh).
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: 4-core linux sandbox, Python 3.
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
from heatpump_optimizer import thermal_model as tm  # noqa: E402
from heatpump_optimizer.valve_store import buffer_capacity  # noqa: E402

SCEN = ("wood_two_tank", "wood_two_tank_smart_write", "wood_coil")
_ORIG_WS = tm.wood_share
LOG = []


def logging_ws(wood_temp, hp_temp, flow_set, floor_temp, margin=tm.WOOD_TANK_MIN_MARGIN):
    region = 1 if wood_temp >= flow_set else (2 if hp_temp > flow_set else 3)
    LOG.append(region)
    return _ORIG_WS(wood_temp, hp_temp, flow_set, floor_temp, margin)


def hp_blind_ws(wood_temp, hp_temp, flow_set, floor_temp, margin=tm.WOOD_TANK_MIN_MARGIN):
    region = 1 if wood_temp >= flow_set else (2 if hp_temp > flow_set else 3)
    LOG.append(region)
    if region == 1:
        return 1.0
    if region == 2:
        useful = max(0.0, wood_temp - floor_temp)
        return min(1.0, max(0.0, useful / max(flow_set - floor_temp, 1e-6)))
    m = max(margin, 1e-6)
    return min(1.0, max(0.0, (wood_temp - flow_set + margin) / m))


def main():
    perturb = "--perturb" in sys.argv
    wood_inv = 0
    stored_falls = 0
    by_region = {1: 0, 2: 0, 3: 0}
    worst_wood = 0.0
    worst_stored = np.inf
    cases = 0
    for name in SCEN:
        s = c.solve(name)  # solve with the production law (the plan itself is not perturbed)
        walk = s["walk"]
        p = walk["model"].params
        cb, cw = buffer_capacity(p), p.wood_tank_thermal_mass
        tm.wood_share = hp_blind_ws if perturb else logging_ws
        try:
            space0, dhw0 = c.walk_inputs(walk)
            n = len(space0)
            pmax = float(p.max_electrical_power)
            for bname, sb in (("plan", space0), ("zero", np.zeros(n)), ("half", np.full(n, 0.5 * pmax))):
                db = None if dhw0 is None else (dhw0 if bname == "plan" else np.zeros(n) if bname == "zero" else np.full(n, 0.5 * pmax))
                LOG.clear()
                base = c.replay(walk, space=sb, dhw=db)
                stride = 1 if bname == "plan" else 4
                for k in list(range(0, n, stride)) + [None]:
                    for d in (1e-4, 0.5, "max"):
                        new = np.array(sb, float)
                        sl = slice(None) if k is None else slice(k, k + 1)
                        new[sl] = np.maximum(new[sl], pmax) if d == "max" else np.minimum(new[sl] + d, max(pmax, 0))
                        if np.array_equal(new, sb):
                            continue
                        LOG.clear()
                        pt = c.replay(walk, space=new, dhw=db)
                        # region per step: wood_share is called once per (sub)step; with n_sub==1 index == step
                        regions = list(LOG)
                        cases += 1
                        dw = pt["wood"] - base["wood"]
                        st = (cb * pt["buffer"] + cw * pt["wood"]) - (cb * base["buffer"] + cw * base["wood"])
                        worst_stored = min(worst_stored, float(np.min(st)))
                        if np.min(st) < -1e-9:
                            stored_falls += 1
                        if np.min(dw) < -1e-12:
                            wood_inv += 1
                            worst_wood = min(worst_wood, float(np.min(dw)))
                            i = int(np.argmax(dw < -1e-12))  # first index where wood fell
                            step = i - 1
                            reg = regions[step] if 0 <= step < len(regions) and len(regions) == n else regions[min(step, len(regions) - 1)]
                            by_region[reg] += 1
        finally:
            tm.wood_share = _ORIG_WS
    print(f"RESULT wood_cases={cases}")
    print(f"RESULT wood_inverting_cases={wood_inv}")
    print(f"RESULT wood_inverting_by_region r1={by_region[1]} r2={by_region[2]} r3={by_region[3]}")
    print(f"RESULT wood_min_diff={worst_wood:.4f} K")
    print(f"RESULT stored_heat_min_diff={worst_stored:.6e} kWh")
    print(f"RESULT stored_heat_falls_cases={stored_falls}")
    c.tail()


if __name__ == "__main__":
    main()
