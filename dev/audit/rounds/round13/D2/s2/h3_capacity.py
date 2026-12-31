#!/usr/bin/env python3
"""D2.M2 capacity-envelope over climate x compressor_modulation (15 cells) x 6 plants x 2 output shares.

Metric: least (plan heat allowed under coordinator:_capacity_caps) / (heat the pump delivered at that outdoor),
        and counts of caps with no reason code, below 60 % of nameplate, or below an on/off pump's minimum.
Key: the cap array returned by _capacity_caps, and the reasons returned by quiet_windows.tighten_caps.
Run: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h3_capacity.py [--perturb]
     --perturb halves the folded heat in memory: least ratio drops under 1 (the instrument moves).
Expected: every *_least_ratio >= 1-1e-9, every count 0. Machine: linux x86_64 cloud box, 4 cores.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_pin
from datetime import datetime
import numpy as np
from harness import FakeHass, FakeEntry, learners_of
from profiles import weather
from custom_components.heatpump_optimizer import const, cop_law, defrost
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from custom_components.heatpump_optimizer.payload import REASON_IDLE_CAPACITY
from custom_components.heatpump_optimizer.quiet_windows import tighten_caps
from custom_components.heatpump_optimizer.thermal_model import heat_per_cop_kw, levels_clamped

MAP = "-15 -7 2 7 12\n35 2.4 2.9 3.6 4.6 5.1\n45 2.0 2.4 3.0 3.7 4.1\n55 1.6 2.0 2.5 3.0 3.3"
PLANTS = {"plain": {}, "valve": {"mixing_valve_mode": "manual"}, "partload": {"heat_pump_cop_partload_derate": 0.15},
          "curve": {"flow_curve_cop_enabled": True}, "map": {"heat_pump_cop_map": MAP, "mixing_valve_mode": "manual"}, "defrost": {}}
k = 0.5 if "--perturb" in sys.argv else 1.0
tot = 0
for cl in ("shoulder", "summer_cool", "summer_warm", "winter_cold", "winter_mild"):
    w = weather(cl, datetime(2026, 1, 15))[0]; outs = np.linspace(float(np.min(w)), float(np.max(w)), 25)
    for mod in ("auto", "modulating", "on_off"):
        least, unreasoned, low, under_min, capped, dearth = np.inf, 0, 0, 0, 0, 0
        for pname, extra in PLANTS.items():
            for share in (1.0, 0.8):
                cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "capacity_curve_enabled": True,
                       "compressor_modulation": mod, "heat_pump_min_power": 3.5, "heat_pump_max_power": 5.0, **extra}
                if pname == "partload": cfg["heat_pump_min_power"] = 1.0
                c = Coord(FakeHass(), FakeEntry(data=cfg)); p, m = c._thermal_params, c._thermal_model
                if pname == "defrost":
                    p.defrost_derate = defrost.DefrostDerate(); p.ambient_humidity = 90.0
                    for _ in range(60):
                        for t in (0.5, 1.5, 2.5, 4.0): p.defrost_derate.observe(t, 90.0, 0.75)
                m.params = p; pm = p.max_electrical_power; tank = 55.0
                def heat(o, kw):
                    cop = m.compute_cop(float(o), flow_temp=tank if p.cop_flow_carnot else None)
                    return float(cop * heat_per_cop_kw(p, kw, cop))
                for o in outs:
                    c._current_state.outdoor_temperature = float(o); c._current_state.buffer_tank_temperature = tank
                    c._pipeline.hub.action = {"power": pm}; c._measured_power = share * pm
                    for _ in range(const.CAPACITY_MIN_SAMPLES + 1):
                        learners_of(c)._fold_capacity(heat(o, share * pm) / (share * pm), k * heat(o, share * pm))
                floor = p.min_electrical_power if levels_clamped(cfg) else None
                caps = c._capacity_caps(outs, None, m, floor)
                _, rs = tighten_caps(None, None, caps, REASON_IDLE_CAPACITY)
                eff = np.full(len(outs), pm) if caps is None else caps
                least = min(least, min(heat(o, cap) / heat(o, share * pm) for o, cap in zip(outs, eff)))
                for i, cap in enumerate(eff):
                    if cap < pm - 1e-9:
                        capped += 1; unreasoned += int(rs[i] != REASON_IDLE_CAPACITY)
                        low += int(cap < 0.6 * pm - 1e-9); under_min += int(floor is not None and cap < floor - 1e-9)
        tot += 1; n = f"{cl}.{mod}"
        print(f"RESULT {n}.least_ratio={least:.9f} ratio"); print(f"RESULT {n}.capped_steps={capped} count")
        print(f"RESULT {n}.unreasoned={unreasoned} count"); print(f"RESULT {n}.under_60pct={low} count"); print(f"RESULT {n}.under_onoff_min={under_min} count")
print(f"RESULT cells={tot} count"); common_pin.tail()
