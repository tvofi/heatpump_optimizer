"""D2-s4-73/77. 73 metric: |solar_aperture scale - 1| by day, true aperture 1, under a constant surplus, production vs means seeded on the first
sample, sun as a daily bell, the published scale fed back into the replay. 77 metric: which draw the house replay reads (kW) on an estimate-power
install, and the basis named for it. Exact."""
from vcommon import *
import dataclasses, math, numpy as np
from types import SimpleNamespace as NS
from datetime import datetime,timedelta,timezone
from heatpump_optimizer import const as k, thermal_model as tm, thermal_learning as tl
print("  learning enabled by default:",[getattr(k,n) for n in dir(k) if "SOLAR_APERTURE" in n and "DEFAULT" in n or n=="SOLAR_APERTURE_LEARNING_ENABLED"])
def run(off,sig,seedm,days=40,seed=0):
    c=coord(solar_radiation_entity="sensor.s",indoor_temp_entity="sensor.i",**{k.CONF_SOLAR_APERTURE_LEARNING_ENABLED:True}); L=c._learned; L._ports=dataclasses.replace(L._ports,frozen=lambda *a,**kw:None)
    p=c._thermal_params; m=L._ports.model(); cap=tl._zone_capacity(p); r=np.random.default_rng(seed); path={}; first=True; g0=lambda i:m.compute_solar_gain(i)/max(m.params.solar_aperture_scale,1e-9)
    for d in range(days):
        pk=r.uniform(250,700)
        for h in range(16):
            i=pk*math.sin(math.pi*(h+.5)/16)
            true=g0(i); mod=m.compute_solar_gain(i); y=true-mod+off; x=mod
            if first and seedm and i>=150: L.solar_aperture["mx"],L.solar_aperture["my"]=x,y; first=False
            L._fold_aperture(NS(solar_radiation=i),y*.5/cap+r.normal(0,sig),.5)
            if L.solar_aperture["n"]>=30: m.params.solar_aperture_scale=L.solar_aperture["scale"]
        if d+1 in (3,5,10,20,40): path[d+1]=round(L.solar_aperture["scale"],3)
    return path
for off in (0,-.1,-.3,-1.,.5):
    result(f"73.surplus{off}",run(off,0.,False),f"scale by day; means seeded {run(off,0.,True)}")
result("73.surplus-0.3.noise",run(-.3,.02,False),f"seeded {run(-.3,.02,True)}")
for src in ("meter","estimate"):
    c=coord(heat_pump_power_entity="sensor.p",indoor_temp_entity="sensor.i",outdoor_temp_entity="sensor.o",dhw_enabled=False,**{k.CONF_POWER_SOURCE:src}); L=c._learned; cfg=L._ports.config()
    from homeassistant.util import dt as du
    now=datetime(2026,1,5,12,tzinfo=timezone.utc); du.freeze(now)
    try:
        L._ports=dataclasses.replace(L._ports,mean_power=lambda *a:3.0,commanded_split=lambda:(2.0,0.0))
        iv=L._space_interval(object(),now-timedelta(minutes=30)); kw=[getattr(iv,f.name) for f in dataclasses.fields(iv)][-1] if dataclasses.is_dataclass(iv) else (iv[4] if iv else None)
    except Exception as e: kw=repr(e)
    result(f"77.{src}",f"replay_draw_kw={kw} (sensor 3.0, commanded 2.0) basis={tm.heat_loss_basis(cfg,False)} basis_earned={tm.heat_loss_basis(cfg,True)}",f"cop_estimated={tm.probe_install(cfg).cop_estimated}")
du.freeze(None)
src=open(k.__file__).read().splitlines(); i=next(j for j,l in enumerate(src) if l.startswith("HEAT_LOSS_BASES")); print("\n".join("   "+l for l in src[i-12:i+1]))
close()
