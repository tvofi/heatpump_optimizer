"""Published payload of one real solve per setup: hash, bytes per key, row counts.

    PYTHONPATH=<root>/tests/hastub python3 payload_probe.py <root> [setup ...]

Compact JSON as the finding measures it. ``hash`` leaves out solve_time_ms. Prints one JSON line per setup.
"""
import asyncio, hashlib, json, os, sys, unittest.mock as mock
root = os.path.abspath(sys.argv[1]); sys.path[:0] = [root + "/tests/hastub", root + "/tests", root + "/custom_components"]; os.chdir(root)
import numpy as np
from homeassistant.util import dt
import plants
from heatpump_optimizer import coordinator as cm
DHW = {"dhw_enabled": True}
SETUPS = {
    "single": DHW, "two_zone": {**DHW, "two_zone_mode": "on"}, "no_dhw": {},
    "combi": {**DHW, "dhw_combi_tank_enabled": True, "dhw_combi_tank_type": "tank_in_tank", "buffer_tank_volume": 500, "mixing_valve_mode": "thermostatic"},
    "meter": {**DHW, "heat_pump_power_entity": "sensor.p", "house_power_entity": "sensor.h", "heat_meter_power_entity": "sensor.q"},
    "observe": {**DHW, "pump_duty_mode": "observe", "heat_pump_mode_entity": "select.m"},
}
HORIZON = ("schedule", "dhw_schedule", "space_plan", "dhw_plan", "horizon")
def compact(v): return json.dumps(v, separators=(",", ":"), default=lambda o: o.tolist() if isinstance(o, (np.generic, np.ndarray)) else str(o))
async def one(name, extra):
    dt.freeze(plants._R9F13_NOW)
    _h, _e, c = plants._r9f13_make("probe_" + name, extra)
    with mock.patch.object(cm, "_await_optimize", plants._r9f13_inline):
        reason = await c.async_run_optimization()
    data = c._build_data_dict()
    try:  # the entity shapes, whatever the payload carries them as
        from heatpump_optimizer import plan_rows
        flat, h = {k: v for k, v in data.items() if k != "horizon"}, plan_rows.horizon_of(data)
        flat |= {"schedule": plan_rows.schedule_rows(h), "dhw_schedule": plan_rows.dhw_schedule_rows(h)}
        for key, rows in (("space_plan", plan_rows.space_forecast), ("dhw_plan", plan_rows.dhw_forecast)):
            if data[key]:
                flat[key] = {**data[key], "forecast": rows(h)}
    except ImportError:
        flat = data
    flat = {k: v for k, v in flat.items() if k != "solve_time_ms"}
    per = {k: len(compact(data[k])) for k in HORIZON if k in data}
    p = c._ctx._thermal_params
    def rows(v): return sum(rows(x) for x in v) + sum(isinstance(x, dict) for x in v) if isinstance(v, list) else sum(map(rows, v.values())) if isinstance(v, dict) else 0
    return {"setup": name, "row_dicts": sum(rows(data[k]) for k in HORIZON if k in data), "flags": [p.dhw_enabled, p.two_zone_enabled, p.combi_tank_active], "reason": reason, "steps": len(c._optimization_result.timestamps) if c._optimization_result else 0,
            "hash": hashlib.sha256(json.dumps(json.loads(compact(flat)), sort_keys=True).encode()).hexdigest()[:16],
            "bytes": len(compact(data)), "horizon_bytes": sum(per.values()), "per": per}
for n in sys.argv[2:] or SETUPS:
    print(json.dumps(asyncio.run(one(n, SETUPS[n]))), flush=True)
