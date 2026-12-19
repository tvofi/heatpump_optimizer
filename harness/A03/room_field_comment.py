#!/usr/bin/env python3
"""A03 D5 harness: ThermalState.room_temperature's inline comment vs what the two-zone step writes there.

Run from the tree root:  PYTHONPATH=tests/hastub python3 <this> --root .
Instrumented symbol: custom_components.heatpump_optimizer.thermal_model:ThermalModel.simulate_step
(two-zone branch, _simulate_step_two_zone). Key of the count: the room_temperature the step DELIVERS
in two-zone mode against upper_floor_temperature of the same returned state, after a step that leaves
the floors apart. RESULT comment_says_upper=1 when the field comment says it is the upper floor temp
in two-zone; RESULT mismatch=1 when it says so and the delivered value differs from the upper floor
by more than 1e-9 K. Null control: the single-zone step, which writes room into upper (mismatch_null).
"""
import argparse, os, sys, re
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
sys.path.insert(0, os.path.abspath(a.root)); sys.path.insert(0, os.path.join(os.path.abspath(a.root), "tests", "hastub"))
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

src = open(os.path.join(a.root, "custom_components/heatpump_optimizer/thermal_model.py"), encoding="utf-8").read()
m = re.search(r"room_temperature: float = [^\n]*#([^\n]*)", src)
says_upper = int(bool(m) and "upper floor temp in two-zone" in m.group(1))

def step(two_zone):
    p = ThermalParameters(two_zone_enabled=two_zone)
    s = ThermalState(room_temperature=21.0, upper_floor_temperature=22.0, lower_floor_temperature=19.0,
                     slab_temperature=24.0, buffer_tank_temperature=40.0)
    out = ThermalModel(p).simulate_step(s, 2.0, 0.0, dt_hours=0.25)
    return out.room_temperature, out.upper_floor_temperature

r2, u2 = step(True)
r1, u1 = step(False)
print(f"RESULT comment_says_upper={says_upper}")
print(f"RESULT two_zone_room_minus_upper_mK={round((r2 - u2) * 1000, 3)}")
print(f"RESULT mismatch={int(says_upper and abs(r2 - u2) > 1e-9)}")
print(f"RESULT mismatch_null={int(says_upper and abs(r1 - u1) > 1e-9)}")
