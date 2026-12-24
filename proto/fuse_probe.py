"""The fuse guard as the scheduled solve gets it (D3-s1-02): the lowest per-step ceiling handed to the solver.

    python3 fuse_probe.py <root>

A 22 A one-phase fuse is 5.06 kW. Three houses besides the pump: 8 kW (over the fuse), 2 kW, and the guard off.
"""
import json, os, sys
root = os.path.abspath(sys.argv[1]); sys.path[:0] = [root + "/tests/hastub", root + "/tests", root + "/custom_components"]; os.chdir(root)
import plants as P
from homeassistant.util import dt
from heatpump_optimizer.plan_step import plan_step_start


def lowest(guard, house_kw):
    dt.freeze(P._R9F13_NOW)
    _h, _e, c = P._r9f13_make(f"fuse_{guard}_{house_kw}", {"fuse_guard_enabled": guard, "main_fuse_amperes": 22, "main_fuse_phases": 1})
    c._measured_house_power, c._measured_power = house_kw, 0.0
    now = dt.now()
    caps = c._solve_record(plan_step_start(now), c._forecast_arrays(now)).inputs.limits.power_caps_extra
    return None if caps is None else round(float(min(caps)), 2)


print(json.dumps({"on, house 8 kW": lowest(True, 8.0), "on, house 2 kW": lowest(True, 2.0), "off, house 8 kW": lowest(False, 8.0)}))
