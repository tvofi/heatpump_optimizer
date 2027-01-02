"""Milliseconds of one settled interval's step, per kind of house. Run as month.py, from the prototype's tree."""
import time
from datetime import datetime, timezone
import kinds
from heatpump_optimizer import saving_house as S
from heatpump_optimizer.thermal_model import ThermalState
for name in ("1z no tank", "1z 500 l valve", "2z no tank", "2z wood tank", "3 groups"):
    opt = kinds.build(kinds.houses()[name], {})[0]
    p = opt.model.params
    s = ThermalState(wood_tank_temperature=45.0 if p.wood_tank_configured else None)
    plan = dict(electrical_power=1.5, outdoor_temp=-5.0, wind_speed=3.0, precipitation=0.0, solar_radiation=50.0, humidity=80.0, external_heat_kw=0.0)
    target = (21.0,) * 3 if p.nzone_active else 21.0
    gap = {}
    times = []
    for _ in range(50):
        t = time.perf_counter()
        gap = S.step(opt, gap, s, s, plan, 0.5, target, fire=False).gap
        times.append(time.perf_counter() - t)
    print(f"{name:16s} median {sorted(times)[25] * 1e3:.2f} ms, worst {max(times) * 1e3:.1f} ms")
