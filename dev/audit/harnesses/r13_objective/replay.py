"""The two replanned days walked again on the same house: room, slab and tank, hour by hour (houses without a valve): replay.py HOUSE|DAY A.json B.json"""
import json, os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from datetime import timedelta
import kinds as K
from heatpump_optimizer.thermal_model import ThermalState, WeatherSeries
from heatpump_optimizer.zone_physics import WalkTrail
from profiles import prices, weather
for cell in sys.argv[3:]:
    name, day = cell.split("|")
    opt, cfg, gas = K.build(K.houses()[name], K.DAYS[day][2])
    tile = lambda a: np.tile(np.asarray(a, float)[::2], 4)[:48]
    price, sky, _ = K.DAYS[day]
    pr = tile(prices(price, K.START))
    out, wind, rain, sun = (tile(a) for a in weather(sky, K.START))
    hrs = np.arange(48) / 2.0
    for f in sys.argv[1:3]:
        r = json.load(open(f))[cell]
        sp, dw = np.array(r["sched"][:48]), np.array(r["sched"][48:])
        s = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]), upper_floor_temperature=21.0,
                         lower_floor_temperature=21.0, dhw_temperature=50.0, buffer_tank_temperature=40.0)
        t = WalkTrail()
        tr = opt.model.simulate_trajectory_with_dhw(s, sp, dw, WeatherSeries(outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun),
                                                    step_hours=hrs, dt_hours=0.5, trail=t)
        rooms = [tr[2], tr[3]] if opt.model.params.several_zones else [tr[0]]
        air = np.mean(rooms, axis=0)[1:]
        e = t.states[-1]
        print(f"{cell} {f}: paid electricity {r['cost']:.1f}, kWh room {sp.sum()/2:.1f} water {dw.sum()/2:.1f}, mean price {np.sum((sp+dw)*pr)/np.sum(sp+dw):.3f}; "
              f"room mean {air.mean():.2f} min {min(x.min() for x in rooms):.2f}, K h under 21: {np.maximum(0,21-air).sum()/2:.1f}; end room {e.room_temperature:.2f} slab {e.slab_temperature:.2f} water {e.dhw_temperature:.1f}")
        print("   kW  ", " ".join(f"{x:.1f}" for x in (sp + dw).reshape(-1, 2).mean(axis=1)))
        print("   room", " ".join(f"{x:.1f}" for x in air[1::2]))
