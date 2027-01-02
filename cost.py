"""What a step and a walk cost in this tree: bytecode instructions (a count, not a time) and processor time. Run in the tree's folder."""
import os, sys, time
from dataclasses import replace
t = os.getcwd()
sys.path[:0] = [t + "/tests/hastub", t + "/tests", t + "/custom_components"]
import numpy as np
from heatpump_optimizer import zone_physics as zp
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
new = hasattr(zp, "StepBooked")
rad, floor = [{"kind": "radiators"}], [{"kind": "floor"}]
two = {"two_zone_mode": "on", "zone_emitters": {"upper": rad, "lower": floor}, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"}
homes = {
    "one floor, no valve": ({"mixing_valve_mode": "none", "buffer_tank_volume": 0.0, "zone_emitters": {"house": floor}, "lower_floor_emitter": "floor"}, False),
    "two floors, no valve": ({"mixing_valve_mode": "none", "buffer_tank_volume": 0.0, **two}, True),
    "two floors, valve": ({"mixing_valve_mode": "smart_read", "buffer_tank_volume": 500.0, **two}, True),
    "two floors, wood tank": ({"mixing_valve_mode": "smart_read", "buffer_tank_volume": 500.0, "topology_layout": "two_tank_4way",
                               "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0, **two}, True),
}
homes["combi tank"] = (homes["two floors, valve"][0], True)
homes["wood tank with coil"] = (homes["two floors, wood tank"][0], True)
extra = {"combi tank": {"dhw_charge_below": 0.6}, "wood tank with coil": {"dhw_wood_coil_enabled": True}}
n = 96
sky = WeatherSeries(outdoor_temps=np.linspace(-8, 2, n), wind_speeds=np.full(n, 3.0), precipitation=np.zeros(n), solar_radiation=np.linspace(0, 200, n))
M = sys.monitoring
def count(job):
    seen = [0]
    def one(code, at):
        seen[0] += 1
    M.use_tool_id(3, "cost")
    M.register_callback(3, M.events.INSTRUCTION, one)
    M.set_events(3, M.events.INSTRUCTION)
    job()
    M.set_events(3, 0)
    M.free_tool_id(3)
    return seen[0]
for name, (cfg, zones) in homes.items():
    if sys.argv[1:] and name not in sys.argv[1:]:
        continue
    p = replace(ThermalParameters.from_config({"dhw_enabled": True, **cfg}), two_zone_enabled=zones, dhw_enabled=True, **extra.get(name, {}))
    model = ThermalModel(p)
    st = ThermalState(room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2, dhw_temperature=47.0,
                      buffer_tank_temperature=38.0, outdoor_temperature=-4.0, solar_radiation=60.0, wood_tank_temperature=55.0 if p.two_tank_modelled else None)
    if new:
        step = lambda: model.simulate_step(st, zp.StepInput(1.5, -3.0, 2.0, 0.0, 100.0, hour_of_day=7.0), 0.25).state
        walk = lambda: model.simulate_trajectory_with_dhw(st, np.full(n, 1.5), np.zeros(n), sky, zp.DhwWalk(np.arange(n) * 0.25, 0.25))
    else:
        step = lambda: model.simulate_step(st, 1.5, -3.0, 2.0, 0.0, 100.0, 0.25, hour_of_day=7.0)
        walk = lambda: model.simulate_trajectory_with_dhw(st, np.full(n, 1.5), np.zeros(n), sky, step_hours=np.arange(n) * 0.25, dt_hours=0.25)
    for _ in range(50):
        step()
    walk()
    calls, real = [0], ThermalModel.simulate_step
    def counted(self, *a, **k):
        calls[0] += 1
        return real(self, *a, **k)
    ThermalModel.simulate_step = counted
    walk()
    ThermalModel.simulate_step = real
    print(f"{name}: the walk calls the step {calls[0]} times")
    def timed(job, times):
        best = 1e9
        for _ in range(9):
            a = time.process_time()
            for _ in range(times):
                job()
            best = min(best, (time.process_time() - a) / times)
        return best * 1e6
    print(f"{name}|step {count(step)} instructions {timed(step, 150):.1f} us|walk {count(walk)} instructions {timed(walk, 2):.0f} us", flush=True)
