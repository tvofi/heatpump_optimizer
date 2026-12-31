import sys; sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np, hashlib
from dataclasses import replace, astuple
from heatpump_optimizer import thermal_model as tm, zone_physics as zp
h=hashlib.sha256(); rng=np.random.default_rng(5); peak=[0,0]; at=0; over=0.0
for house in range(24):
    p=replace(tm.ThermalParameters(),two_zone_enabled=bool(house%2),mixing_valve_mode="none",wind_sensitivity=.05,pump_max_outlet_c=45.,max_electrical_power=20.)
    m=tm.ThermalModel(p); s=tm.ThermalState()
    winds=rng.uniform(0,15,40); dts=rng.uniform(.05,1,20)
    for i in range(400):  # 40 winds x 20 lengths, met again and again: both stores fill and empty many times
        s=m.simulate_step(s,float(rng.uniform(0,20)),float(rng.uniform(-20,15)),float(rng.choice(winds)),0.,dt_hours=float(rng.choice(dts))); h.update(repr((astuple(s),m._step_buffer_refused)).encode())
        pl=m._prepared_plant; peak=[max(peak[0],len(pl.ops_cache)),max(peak[1],len(pl.limits_cache))]
    for _ in range(400):  # pump heat exactly at the certificate's bound
        dt=float(rng.choice(dts)); L=pl.direct_limits(dt); x=rng.uniform(15,45,pl.n_nodes).tolist()
        kw=L.sure*(L.ceiling_c-max(x[j] for j in pl.places_t)); q,r=zp._direct_q_list(pl,x,kw,kw,dt,L); h.update(repr((q,r)).encode()); at+=1; over=max(over,r)
print("peak",peak,"at-bound",at,"refused",over,h.hexdigest()[:16])
