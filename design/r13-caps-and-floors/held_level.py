"""A limit between the pump's own lowest level and a level the power loop holds: what the ceilings become when the held level is handed on as the lowest.

Run: PYTHONPATH=tests/hastub python3 held_level.py REPO
"""
import sys
from dataclasses import replace
sys.argv = [sys.argv[0], sys.argv[1], "limits"]
exec(open(sys.argv[0].replace("held_level.py", "arms.py")).read().split('if ARM == "relief":')[0])
from heatpump_optimizer import runs, solve_record
coord = make("held", {"compressor_modulation": "modulating", "heat_pump_min_power": 1.0, "heat_pump_max_power": 5.0, **LIM})[2]
coord.hass.states.set("input_number.limit", FakeState("2.5", attributes={"unit_of_measurement": "kW"}))
rec = coord._solve_record(cm.plan_step_start(NOW), coord._forecast_arrays(NOW))
n = len(rec.horizon.prices)
for name, lowest in (("own lowest level 1.0", 1.0), ("held level 3.0 as the lowest", 3.0)):
    lim = solve_record.limits_for(rec.readings, rec.config, replace(rec.params, min_electrical_power=lowest), cm.plan_step_start(NOW), n, {})
    caps = lim["power_caps_extra"]
    off = runs.off_under_floor(None, caps, lowest)
    print(f"HELD limit 2.5 kW, {name}: ceiling {caps.min():.1f} kW, gives way to {None if lim['relief'] is None else float(lim['relief'][0].min())}, "
          f"steps off {0 if off is None else int(off.sum())} of {n}", flush=True)
