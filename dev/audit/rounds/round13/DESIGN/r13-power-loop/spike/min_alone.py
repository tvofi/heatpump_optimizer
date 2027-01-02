"""One winter day's solve of the floor house with a higher lowest level: booked steps under it, with and without whole runs.

    PYTHONPATH=tests/hastub python3 min_alone.py      from the root, with r13_power_loop.py beside m5_level.py on sys.path
"""
import copy, dataclasses, sys
sys.path[:0] = ["dev/audit/harnesses"]
import r13_power_loop as h
h.UNIT[0] = "flow"
cfg, params = h.build("floor")
t = cfg["target_temperature"]
out, wind, rain, sun = (x[:96] for x in h.weather("winter_mild", h.START))
for low in (params.min_electrical_power, 2.4, 3.9):
    for runs in (False, True):
        opt = h.HeatPumpOptimizer(h.ThermalModel(dataclasses.replace(copy.deepcopy(params), min_electrical_power=low)),
                                  dataclasses.replace(h.solve_config(cfg), clamp_planned_levels=runs))
        st = h.ThermalState(room_temperature=t, slab_temperature=t + 1, outdoor_temperature=float(out[0]), upper_floor_temperature=t,
                            lower_floor_temperature=t, dhw_temperature=52.0, buffer_tank_temperature=35.0)
        p = opt.optimize(inputs=h.solve_inputs(initial_state=st, prices=h.prices("winter_moderate", h.START)[:96], outdoor_temps=out, wind_speeds=wind,
                                               precipitation=rain, solar_radiation=sun, start_time=h.START)).power_schedule
        on = [x for x in p if x > 0.05]
        print(f"lowest {low:.1f} kW, whole runs {runs}: {sum(x < low - 1e-6 for x in on)} of {len(on)} running steps under it")
