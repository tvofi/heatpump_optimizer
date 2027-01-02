"""Two questions on a house behind a valve. Run in a tree: python reference_slab.py

1. The thermostat the saving is measured against, in a two-floor house whose slab is fed around the valve: how warm does it hold the lower
   floor (target 21.0)? Control: the same house with both floors behind the valve.
2. A tank whose highest temperature is under what the curve asks: how much does the plan buy, and where do the rooms end? Control: 60 C.
"""
from datetime import datetime

import numpy as np
from profiles import house, solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM


def made(**over):
    cfg = house(dhw=False, mixing_valve_mode="smart_read", buffer_tank_volume=500.0, comfort_temp_day=21.0, comfort_temp_night=21.0, **over)
    p = TM.ThermalParameters.from_config(cfg)
    p.dhw_enabled = False
    return O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig.from_mapping(cfg))


def start(out):
    return TM.ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, slab_temperature=24.0,
                           buffer_tank_temperature=35.0, outdoor_temperature=out)


def weather(n, out):
    return {"outdoor_temps": np.full(n, out), "wind_speeds": np.full(n, 2.0), "precipitation": np.zeros(n), "solar_radiation": np.zeros(n)}


KINDS = (("radiators", "floor"), ("floor", "radiators"), ("radiators", "radiators"), ("floor", "floor"))
for out in (-10.0, 0.0):
    for (up, low), layout in [(KINDS[0], "valve_upper_direct_slab"), *((kind, "single_tank_valve") for kind in KINDS)]:
        opt = made(two_zone=True, upper_floor_emitter=up, lower_floor_emitter=low, topology_layout=layout)
        n = 96
        power, end = opt._compute_baseline_power(O.WeatherSeries(**weather(n, out)), start(out), 0.25, np.full(n, 21.0))
        r = opt.optimize(inputs=solve_inputs(initial_state=start(out), prices=1.0 + 0.5 * np.sin(np.arange(n) / 96 * 4 * np.pi), start_time=datetime(2026, 1, 15), **weather(n, out)))
        print(f"{out:5.1f} C, {up:9s} over {low:9s} {layout:23s}: reference ends upper {end.upper_floor_temperature:5.2f} lower {end.lower_floor_temperature:5.2f}, {power.sum() / 4:5.1f} kWh; "
              f"plan's mean upper {np.mean(r.upper_temp_trajectory):5.2f} lower {np.mean(r.lower_temp_trajectory):5.2f}, {sum(r.power_schedule) / 4:5.1f} kWh, saving shown {r.savings_percentage:5.1f} %", flush=True)

n = 96
for out in (-12.0, 0.0):
    for top in (38.0, 60.0):
        opt = made(upper_floor_emitter="radiators", lower_floor_emitter="radiators", buffer_max_temperature=top)
        r = opt.optimize(inputs=solve_inputs(initial_state=start(out), prices=1.0 + 0.5 * np.sin(np.arange(n) / 96 * 4 * np.pi), start_time=datetime(2026, 1, 15), **weather(n, out)))
        rooms, p = r.room_temp_trajectory, np.asarray(r.power_schedule)
        print(f"plan at {out:5.1f}, tank at most {top}: {p.sum() / 4:5.1f} kWh, {int((p > 5.9).sum())} of 96 steps at full power, room at 12 and 24 h "
              f"{rooms[48]:.2f} {rooms[-1]:.2f}, tank highest {max(r.buffer_temp_trajectory or [0]):.1f}, told {sorted(k for k in r.predictive_info if 'breach' in k or 'refus' in k or 'waste' in k)}", flush=True)
