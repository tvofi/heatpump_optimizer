"""D2 M2 priced-inputs-surface, supply-temperature input: the supply the
priced COP reads against (i) the supply the arbiter commands on a heating step
under each space_setpoint_unit, and (ii) the supply the model's own emitter
conductance needs to pass the step's priced heat.

Metric (one line): per (unit x modulation) cell, over the five climates' plans
(HeatPumpOptimizer.optimize, as m2_priced_surface.py builds them), on every
step with space draw > MIN_RUNNING_DRAW_KW:
  priced_supply  = the flow compute_cop resolves (curve_flow_temp under
                   flow_curve_cop, else the reference flow, cop_flow_reference_temp);
  cmd_supply     = pump_arbiter's heating write mapped to supply:
                   thermal_model.flow_setpoint_for_level(level, p_min, p_max,
                   pump_arbiter._heat_ceiling_c(cfg), floor) with the floor
                   pump_arbiter._floor_on_c would take on an unread inlet
                   (_as_target(cfg, FLOW_HOLD_C)), plus RETURN_SUPPLY_OFFSET_K on
                   a return target; None on an indoor target;
  emitter_supply = target + P*COP*partload / UA_em, UA_em the emitter
                   conductance ThermalModel.flow_target_for_indoor uses
                   (max_electrical_power*cop_nominal_floored/emitter_design_delta_t).
RESULT lines: cmd_cop_ratio = energy-weighted compute_cop / _cop_law(at cmd_supply);
              emitter_excess_k = max(emitter_supply - max(priced_supply, ref)).
Count key: the priced COP the seam returns (ThermalModel.compute_cop) and the
level the plan ships (power_schedule).

Command:  PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_priced_supply.py [--curve]
          --curve sets flow_curve_cop_enabled (the opt-in curve lift).
          --perturb-ceiling sets flow_heat_c to 36 (the configured heating ceiling):
          cmd_cop_ratio must fall towards 1.
Expected: unit-independent priced COP (identical priced_cop_hash across units);
          emitter_excess_k <= 1.0 K (the model's priced supply is self-consistent).
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared linux sandbox.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys
import time
import hashlib
sys.path[:0] = ["tests/hastub", "tests", "custom_components", "."]

import numpy as np

from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer import pump_arbiter as pa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m2_priced_surface import CLIMATES, UNITS, MODS, cell_cfg, fingerprint, solve

CURVE = "--curve" in sys.argv
CEIL = "--perturb-ceiling" in sys.argv
#: Perturbation of the emitter arm: the configured heat-pump max power halved
#: (3 kW), so no step's priced heat outruns the emitter's design point.
PMAX = "--perturb-pmax" in sys.argv


def main():
    c0, th0 = time.process_time(), time.thread_time()
    hashes = {}
    for unit in UNITS:
        for mod in MODS:
            cfg = cell_cfg(unit, mod)
            if CURVE:
                cfg["flow_curve_cop_enabled"] = True
            if CEIL:
                cfg["flow_heat_c"] = 36.0
            if PMAX:
                cfg["heat_pump_max_power"] = 3.0
            _, _, tp, oc = fingerprint(cfg)
            h = hashlib.sha256()
            num = den = 0.0
            excess = -1e9
            n_heat = 0
            e_num = e_den = 0.0
            over1 = 0
            per_climate = {}
            for climate in CLIMATES:
                opt, res, pr, dt = solve(tp, oc, climate)
                model = opt.model
                p = model.params
                ref = p.cop_flow_reference_temp
                ua = p.max_electrical_power * p.cop_nominal_floored / p.emitter_design_delta_t_floored
                space = np.asarray(res.power_schedule, float)
                outs = np.asarray(res.outdoor_temps, float)
                ceiling = pa._heat_ceiling_c(cfg)
                floor = pa._as_target(cfg, pa.FLOW_HOLD_C)
                for k, P in enumerate(space):
                    out = float(outs[k])
                    cop = float(model.compute_cop(out))
                    h.update(np.float64(cop).tobytes())
                    if P <= tm.MIN_RUNNING_DRAW_KW:
                        continue
                    n_heat += 1
                    priced_supply = model.curve_flow_temp(out) if p.flow_curve_cop else ref
                    heat = P * cop * float(tm.partload_factor(p, P))
                    emitter = p.flow_curve_indoor_target + heat / ua
                    gap_k = emitter - max(priced_supply if priced_supply is not None else ref, ref)
                    excess = max(excess, gap_k)
                    per_climate[climate] = max(per_climate.get(climate, -1e9), gap_k)
                    over1 += int(gap_k > 1.0)
                    e_cop = float(model._cop_law(out, None, max(emitter, priced_supply or ref)))
                    e_num += P * cop
                    e_den += P * e_cop
                    if unit == "indoor":
                        continue
                    w = tm.flow_setpoint_for_level(P, p.min_electrical_power, p.max_electrical_power, ceiling, floor)
                    supply = w + (pa.RETURN_SUPPLY_OFFSET_K if unit == "return" else 0.0)
                    cmd_cop = float(model._cop_law(out, None, supply))
                    num += P * cop
                    den += P * cmd_cop
            tag = f"{unit}_{mod}"
            hashes[tag] = h.hexdigest()[:12]
            print(f"RESULT {tag}_heating_steps={n_heat} count")
            print(f"RESULT {tag}_priced_cop_hash={hashes[tag]}")
            print(f"RESULT {tag}_emitter_excess_k={excess:.3f} K")
            print(f"RESULT {tag}_emitter_steps_over_1k={over1} count")
            print(f"RESULT {tag}_emitter_cop_overstate={(e_num / e_den - 1.0) if e_den else 0.0:.4f} ratio")
            for c, v in per_climate.items():
                print(f"RESULT {tag}_emitter_excess_k_{c}={v:.3f} K")
            print(f"RESULT {tag}_cmd_cop_ratio={(num / den) if den else float('nan'):.4f} ratio")
    print(f"RESULT units_share_priced_cop={len({hashes[f'{u}_{m}'] for u in UNITS for m in MODS if m == 'on_off'}) == 1}")
    cpu, th = time.process_time() - c0, time.thread_time() - th0
    print(f"RESULT thread_factor={cpu / max(th, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=" + next((l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin')), 'na'))


if __name__ == "__main__":
    main()
