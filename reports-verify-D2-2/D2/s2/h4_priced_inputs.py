#!/usr/bin/env python3
"""D2.M2 priced-inputs-surface over space_setpoint_unit x compressor_modulation (9 cells).

Metric: degC between the flow thermal_model:ThermalModel.curve_flow_temp prices and the supply the probe read, after
        flow_lift:FlowCurveBias learned it; and the COP change each configured input makes through from_config.
Key: the value of curve_flow_temp / compute_cop.
Run: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h4_priced_inputs.py [--perturb]
     --perturb zeroes the learned bias: flow_error rises from 0 to tens of kelvin.
Expected: flow_error_max < 1e-6 in every cell; inverse_error_max < 1e-9. Machine: linux x86_64 cloud box, 4 cores.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_pin
import numpy as np
from custom_components.heatpump_optimizer.flow_lift import FlowCurveBias, curve_supply_temp
from custom_components.heatpump_optimizer import thermal_model as tm
from custom_components.heatpump_optimizer import pump_arbiter as pa
from custom_components.heatpump_optimizer.entry_config import EntryConfig

BASE = {"heat_pump_supply_temp_entity": "sensor.supply", "flow_curve_cop_enabled": True}
SURFACE = {"cop_nominal": {"heat_pump_cop_nominal": 4.5}, "max_power": {"heat_pump_max_power": 8.0}, "min_power": {"heat_pump_min_power": 2.0},
           "partload": {"heat_pump_cop_partload_derate": 0.15}, "valve": {"mixing_valve_mode": "manual"},
           "map": {"heat_pump_cop_map": "-15 7\n35 2.4 4.6\n55 1.6 3.0"}}
def cop_heat(cfg, o=-5.0, kw=3.0):
    p = tm.ThermalParameters.from_config(cfg); m = tm.ThermalModel(p)
    return float(tm.delivered_heat_kw(p, m.compute_cop(o, flow_temp=50.0), kw))
ref = {}
for u in ("flow", "indoor", "return"):
    for mod in ("auto", "modulating", "on_off"):
        cfg = {**BASE, "space_setpoint_unit": u, "compressor_modulation": mod}; err = 0.0
        for supply in (35.0, 45.0, 55.0, 70.0):
            for o in (-12.0, -2.0, 6.0, 13.0, 19.0):
                p = tm.ThermalParameters.from_config(cfg); m = tm.ThermalModel(p); b = FlowCurveBias()
                for _ in range(300): b.observe(supply, curve_supply_temp(m, o, p.flow_curve_indoor_target))
                p.flow_curve_bias = 0.0 if "--perturb" in sys.argv else b.bias_k
                err = max(err, abs(m.curve_flow_temp(o) - supply))
        n = f"{u}.{mod}"; print(f"RESULT {n}.flow_error_max={err:.3g} K")
        base = cop_heat(cfg); moved = {s: round(cop_heat({**cfg, **x}) / base - 1, 6) for s, x in SURFACE.items()}
        ref.setdefault("b", (base, moved)); print(f"RESULT {n}.differs_from_first_cell={int((base, moved) != ref['b'])} count")
        print(f"RESULT {n}.setpoint_for_45C_supply={pa._as_target(EntryConfig.from_mapping(cfg), 45.0) if u != 'indoor' else 'n/a'} degC")
        print(f"RESULT {n}.levels_clamped={int(tm.levels_clamped(cfg))} bool")
for s, v in ref["b"][1].items(): print(f"RESULT input.{s}.heat_change={v} ratio")
# inverse of the priced law, with the other leg beside it, over the band
e = bad = 0
for d in (0.0, 0.05, 0.15, 0.4):
    for pmin, pmax in ((0.0, 5.0), (1.0, 5.0), (0.5, 8.0)):
        p = tm.ThermalParameters(min_electrical_power=pmin, max_electrical_power=pmax, cop_partload_derate=d)
        for cop in (1.0, 1.05, 1.3, 3.5):
            prev = -1.0
            for x in np.linspace(0.0, pmax, 101):
                h = float(tm.delivered_heat_kw(p, cop, float(x))); bad += int(h < prev - 1e-12); prev = h
                e = max(e, abs(float(tm.delivered_heat_kw(p, cop, tm.power_for_heat_kw(p, cop, h))) - h))
print(f"RESULT inverse_error_max={e:.3g} kW"); print(f"RESULT heat_falls_with_power={bad} count")
# what an unprobed plant commanded to the integration's own FLOW_HEAT_C would cost against the 35 degC price
m = tm.ThermalModel(tm.ThermalParameters())
for o in (-12.0, 1.5, 6.0): print(f"RESULT unprobed_cop_35_over_{pa.FLOW_HEAT_C:g}C_at_{o:g}={m.compute_cop(o)/m.compute_cop_dhw(o, pa.FLOW_HEAT_C):.4f} ratio")
common_pin.tail()
