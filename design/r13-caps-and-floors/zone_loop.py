"""Closed loop of three zone groups (one unheated) for 16 hours from 06:00; the solver's own model stands in as the house.

Run: python3 zone_loop.py REPO none|design|obey   (limit 0.5 kW standing unless none; obey: the ceiling never gives way)
"""
import sys
MODE = sys.argv[2]
sys.argv = [sys.argv[0], sys.argv[1], "limits"]
exec(open(sys.argv[0].replace("zone_loop.py", "arms.py")).read().split('if ARM == "relief":')[0])
from dataclasses import replace
from heatpump_optimizer import zone_physics, optimizer as om
ON = {"compressor_modulation": "on_off", "heat_pump_min_power": 3.0, "heat_pump_max_power": 3.0}
coord = make(f"zones {MODE}", {**ON, const.CONF_ZONE_GROUPS: groups(3), **({} if MODE == "none" else LIM)})[2]
heated = None
short = low = None
cost = kwh = 0.0
step = timedelta(minutes=30)
for k in range(32):
    at = NOW + k * step
    dt_util.freeze(at)
    if MODE != "none":
        coord.hass.states.set("input_number.limit", FakeState("0.5", attributes={"unit_of_measurement": "kW"}))
    try:
        rec = coord._solve_record(cm.plan_step_start(at), coord._forecast_arrays(at))
        inputs = rec.inputs
        if MODE == "obey":
            inputs = replace(inputs, limits=replace(inputs.limits, relief=None, power_caps_extra=np.zeros(len(inputs.limits.power_caps_extra))))
        model = cm.ThermalModel(rec.params)
        plan = cm.HeatPumpOptimizer(model, rec.config).optimize(inputs=inputs)
    except ValueError as err:
        print("stopped at", k, err); break
    START = coord._ctx._current_state
    dt = rec.config.dt_hours
    m = int(round(0.5 / dt))
    f = inputs.forecast
    we = om.WeatherSeries(outdoor_temps=f.outdoor_temps[:m], wind_speeds=f.wind_speeds[:m], precipitation=f.precipitation[:m], solar_radiation=f.solar_radiation[:m])
    p = np.asarray(plan.power_schedule[:m], float)
    run = model.simulate_trajectory_batch(START, p[None], we, dt_hours=dt, step_hours=np.array([(at.hour + at.minute / 60 + i * dt) % 24 for i in range(m)]))
    air = run["zone_air"][0]
    floor = np.array([g.min_temp if getattr(g, "min_temp", None) is not None else rec.config.min_temp for g in rec.params.zone_groups], float)
    gap = np.maximum(0.0, floor - air[:, -1])
    short = gap * 0.5 if short is None else short + gap * 0.5
    low = air[:, -1] if low is None else np.minimum(low, air[:, -1])
    cost += float((p * dt * np.asarray(f.prices[:m])).sum()); kwh += float(p.sum() * dt)
    coord._ctx = replace(coord._ctx, _current_state=zone_physics.end_state(START, run, we))
    if k % 8 == 7:
        print(f"ZONES {MODE} {(k + 1) / 2} h: lowest {low.round(2).tolist()}, K h under {short.round(2).tolist()}, now {air[:, -1].round(2).tolist()}, {kwh:.1f} kWh, cost {cost:.2f}, heated {[g.emitter_share > 0 for g in rec.params.zone_groups]}, floors {floor.tolist()}", flush=True)
print("ZONESEND", MODE, flush=True)
