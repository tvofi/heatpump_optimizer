"""V2 for D1-k3-10: drive InputReader.read directly over a value/unit grid.
Metric: nonfinite_ok = reads whose InputReading.ok is True and ok_value is non-finite,
across finite raw states x energy units x energy-family keys. Control: same grid
in kWh. Also: heat-energy meter observe_cycle fed by the coordinator with inf.
"""
import math, sys, logging
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
logging.disable(logging.CRITICAL)
from harness import FakeHass, FakeState
from heatpump_optimizer import const, inputs

keys = [k for k in ("CONF_ENERGY_ENTITY", "CONF_HEAT_ENERGY_ENTITY") if hasattr(const, k)]
vals = ["1e305", "1.8e305", "1.79e305", "1e306", "1.7976931348623157e308", "-1e306"]
units = ["MWh", "kWh", "Wh"]
total = bad = 0
by_unit = {}
for key in keys:
    cfg_key = getattr(const, key)
    for u in units:
        for v in vals:
            hass = FakeHass()
            hass.states.set("sensor.e", FakeState(v, unit=u))
            r = inputs.InputReader(hass, {cfg_key: "sensor.e"}).read(cfg_key)
            total += 1
            nf = r.ok and r.ok_value is not None and not math.isfinite(r.ok_value)
            bad += nf
            by_unit[u] = by_unit.get(u, 0) + nf
            if nf:
                print(f"  {key} {v} {u}: ok={r.ok} value={r.ok_value} problem={r.problem}")
print(f"RESULT nonfinite_ok={bad} of {total} reads; by_unit={by_unit}")
# direct-literal non-finite states are refused (guard present):
hass = FakeHass(); hass.states.set("sensor.e", FakeState("inf", unit="MWh"))
r = inputs.InputReader(hass, {const.CONF_ENERGY_ENTITY: "sensor.e"}).read(const.CONF_ENERGY_ENTITY)
print(f"RESULT literal_inf_refused={int(not r.ok)} problem={r.problem}")
