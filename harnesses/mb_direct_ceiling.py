"""mb_direct_ceiling -- the unvalved (direct) plant has no supply-temperature ceiling on delivery.

Metric: per golden scenario, the published walk (mb_common: the ThermalModel.simulate_trajectory_with_dhw
/ simulate_trajectory call bit-equal to the result) is replayed at constant space power p_max
(DHW, where present, at p_max too) under outdoor shifts {0, -20 K, +15 K}; the metric is
  over_ceiling = number of (zone store, step) samples above the pump's heating-flow ceiling
                 thermal_model.configured_flow_heat_c(cfg) (default const.DEFAULT_FLOW_HEAT_C = 55 C),
                 zone stores = room/upper/lower/slab, tolerance 1e-9 K;
  max_zone     = the hottest zone/slab temperature reached, C.
Count key: zone temperatures returned by the production walk (ThermalModel.simulate_step ->
_simulate_step_single / _simulate_step_two_zone).
PERTURBATION (--perturb): the delivery a supply-temperature ceiling implies, in memory:
_simulate_step_single / _simulate_step_two_zone (unvalved steps only) receive
electrical_power * clip((ceiling - T_slab) / emitter_design_delta_t_floored, 0, 1), i.e. the
direct circuit's heat falls to zero as the slab reaches the flow ceiling (a valved step is passed
through untouched). over_ceiling must fall to 0.
NULL CONTROL: the valved scenarios (valve_storage*, wood_*, valve_upper_direct_slab): emitter
delivery there is ua*(t_mix - zone) with t_mix <= tank, so over_ceiling is 0 at baseline and
under the perturbation alike.

Command (repo root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/mb_direct_ceiling.py [--perturb] [scenario ...]
Expected: baseline RESULT direct_over_ceiling_total=1356 (+-0, deterministic), valved_over_ceiling_total=0;
--perturb: direct_over_ceiling_total=0, valved 0.
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: 4-core linux sandbox, Python 3.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import dataclasses  # noqa: E402
import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402

import mb_common as c  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import mixing_valve  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

ZONES = ("room", "upper", "lower", "slab")
TOL = 1e-9
_S1 = tm.ThermalModel._simulate_step_single
_S2 = tm.ThermalModel._simulate_step_two_zone
CEIL = {"v": 55.0}


def _factor(model, state):
    p = model.params
    if (p.mixing_valve_mode or mixing_valve.MODE_NONE) in mixing_valve.THROTTLING_MODES:
        return 1.0
    return min(1.0, max(0.0, (CEIL["v"] - state.slab_temperature) / p.emitter_design_delta_t_floored))


def s1(self, state, electrical_power, *a, **k):
    return _S1(self, state, electrical_power * _factor(self, state), *a, **k)


def s2(self, state, electrical_power, *a, **k):
    return _S2(self, state, electrical_power * _factor(self, state), *a, **k)


def config_of(name):
    spec = golden.SCENARIOS[name]
    cfg = golden.house(two_zone=spec.get("two_zone", False), dhw=spec.get("dhw", True))
    cfg.update(spec.get("config_overrides") or {})
    return cfg


def main():
    perturb = "--perturb" in sys.argv
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(golden.SCENARIOS)
    direct_total = valved_total = 0
    for name in names:
        s = c.solve(name)  # the plan is solved with production code; only the replay is perturbed
        walk = s["walk"]
        p = walk["model"].params
        valved = (p.mixing_valve_mode or mixing_valve.MODE_NONE) in mixing_valve.THROTTLING_MODES
        ceiling = float(tm.configured_flow_heat_c(config_of(name)))
        CEIL["v"] = ceiling
        space0, dhw0 = c.walk_inputs(walk)
        n = len(space0)
        pmax = float(p.max_electrical_power)
        over = 0
        hottest = -np.inf
        if perturb:
            tm.ThermalModel._simulate_step_single, tm.ThermalModel._simulate_step_two_zone = s1, s2
        try:
            for shift in (0.0, -20.0, 15.0):
                w = walk["kwargs"]["weather"]
                wk = dict(walk)
                wk["kwargs"] = dict(walk["kwargs"], weather=dataclasses.replace(
                    w, outdoor_temps=np.asarray(w.outdoor_temps, float) + shift))
                tr = c.replay(wk, space=np.full(n, pmax), dhw=None if dhw0 is None else np.full(n, pmax))
                for z in ZONES:
                    if z in tr:
                        v = np.asarray(tr[z], float)
                        over += int(np.sum(v > ceiling + TOL))
                        hottest = max(hottest, float(np.max(v)))
        finally:
            tm.ThermalModel._simulate_step_single, tm.ThermalModel._simulate_step_two_zone = _S1, _S2
        if valved:
            valved_total += over
        else:
            direct_total += over
        print(f"RESULT direct_ceiling[{name}] valved={valved} ceiling={ceiling:.1f}C over_ceiling={over} "
              f"max_zone={hottest:.3f}C", flush=True)
    print(f"RESULT direct_over_ceiling_total={direct_total}")
    print(f"RESULT valved_over_ceiling_total={valved_total}")
    c.tail()


if __name__ == "__main__":
    main()
