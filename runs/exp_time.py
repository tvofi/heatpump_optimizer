import time, dataclasses, numpy as np
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
for two in (False, True):
    for vm in ("none", "manual"):
        m = ThermalModel(ThermalParameters(two_zone_enabled=two, mixing_valve_mode=vm, mixing_valve_target=21.)); s = ThermalState(room_temperature=21., upper_floor_temperature=21., lower_floor_temperature=21., slab_temperature=24., buffer_tank_temperature=40., outdoor_temperature=0.)
        best = 9
        for _ in range(7):
            t = time.perf_counter(); [m.simulate_step(s, 1., 0.) for _ in range(500)]; best = min(best, time.perf_counter()-t)
        print("two" if two else "one", vm, f"{best/500*1e6:.1f} us a step")
