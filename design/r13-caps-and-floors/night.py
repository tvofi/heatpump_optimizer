"""A limit of 0 kW at 23:00 and an evening tank: the steps the ceiling stays 0, per tank; and the span per plan interval."""
import sys
sys.argv = [sys.argv[0], sys.argv[1], "limits"]
src = open(sys.argv[0].replace("night.py", "arms.py")).read().split('if ARM == "relief":')[0]
exec(src)
from datetime import timezone
from dataclasses import replace
from heatpump_optimizer.dhw_schedule import parse_windows
for spec in ("14:00-22:00", "06:00-09:00,17:00-22:00"):
    for tank in (50.0, 41.0, 38.0, 22.0):
        dt_util.freeze(NOW)
        coord = make(f"night {spec} {tank}", {**ONOFF, "dhw_enabled": True, "dhw_tank_volume": 200.0, **LIM})[2]
        coord.hass.states.set("input_number.limit", FakeState("0", attributes={"unit_of_measurement": "kW"}))
        coord._ctx = replace(coord._ctx, _current_state=replace(coord._ctx._current_state, dhw_temperature=tank))
        rec = coord._solve_record(cm.plan_step_start(NOW), coord._forecast_arrays(NOW))
        rec.params.dhw_windows = parse_windows(spec)
        plan = cm.HeatPumpOptimizer(cm.ThermalModel(rec.params), rec.config).optimize(inputs=rec.inputs)
        c, lim = plan.ceilings_kw, rec.inputs.limits.power_caps_extra
        kw = np.asarray(plan.power_schedule) + np.asarray(plan.dhw_power_schedule)
        print(f"NIGHT windows {spec}, now 06:00, tank {tank}: limit 0 for {int((lim <= 0).sum()) * rec.config.dt_hours} h, held {(int(np.argmax(c > 0)) if (c > 0).any() else len(c)) * rec.config.dt_hours} h; first kW {np.round(kw[:8], 1).tolist()}", flush=True)
for iv in (15, 30, 60, 120):
    at = NOW.replace(hour=6, minute=28); dt_util.freeze(at)
    coord = make(f"span {iv}", {**LIM, "optimization_interval": iv})[2]
    coord.hass.states.set("input_number.limit", FakeState("0", attributes={"unit_of_measurement": "kW"}))
    rec = coord._solve_record(cm.plan_step_start(at), coord._forecast_arrays(at))
    lim = rec.inputs.limits.power_caps_extra
    print(f"SPAN interval {iv} min, asked 28 past: held {int((lim <= 0).sum()) * rec.config.dt_hours * 60:.0f} min from {cm.plan_step_start(at):%H:%M}", flush=True)
