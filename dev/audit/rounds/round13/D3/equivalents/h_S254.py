"""S254: two-floor house, mild sunny start (no heat needed now), cold night ahead. optimize()'s published saving."""
import numpy as np
from hx import *
out = np.r_[np.full(8, 24.0), np.linspace(20, 4, 16)]
sun = np.r_[np.full(8, 500.0), np.zeros(16)]
for valve in ("none", "manual"):
    o = opt_of(house(two_zone=True, dhw=False, mixing_valve_mode=valve))
    s = ThermalState(room_temperature=21.5, slab_temperature=22.0, outdoor_temperature=24.0, upper_floor_temperature=21.5,
                     lower_floor_temperature=21.5, buffer_tank_temperature=25.0)
    w = om.WeatherSeries(outdoor_temps=out, wind_speeds=np.zeros(24), precipitation=np.zeros(24), solar_radiation=sun)
    h = om._thermostat_held_state(o.model, s, w, 21.0, 0.5)
    print(valve, "held upper/lower/slab/tank", [round(float(x), 3) for x in (h.upper_floor_temperature, h.lower_floor_temperature, h.slab_temperature, h.buffer_tank_temperature)])
    show(valve, o.optimize(inputs=inputs(s, 24, out, 1.5, sun=sun)))
