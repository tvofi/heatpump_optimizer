# differential: the walk's own tank against the tank walked again, derate off
import itertools,numpy as np
from dataclasses import replace
from functools import partial
from custom_components.heatpump_optimizer import thermal_model as tm, dhw_charges as d, const as C
cnt={};fin=True
rng=np.random.default_rng(3); n=96; worst=0;bad=[]
H=np.arange(n)*.25
for combi,outlet,layout,coil,off in itertools.product((None,"coil","layered"),(None,50.0),(None,"two_zone"),(0,1),(0.,3.)):
  for share in (0.,.3):
    cfg={C.CONF_DHW_ENABLED:True,C.CONF_DHW_TANK_VOLUME:200.,C.CONF_BUFFER_TANK_VOLUME:500.}
    if outlet: cfg[C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP]=outlet
    p=tm.ThermalParameters.from_config(cfg)
    ch=dict(charge_offset_dhw_k=off)
    if layout: ch["two_zone_enabled"]=True
    if combi: ch.update(one_store=True,dhw_charge_below=share,mixing_valve_mode="manual")
    elif share: continue
    if coil and not combi: ch.update(dhw_wood_coil_enabled=True,wood_tank_configured=True,wood_tank_volume=500.,mixing_valve_mode="manual")
    try: p=replace(p,**ch)
    except Exception as e: print("skip",e); continue
    m=tm.ThermalModel(p); st=tm.ThermalState(dhw_temperature=48.,wood_tank_temperature=60. if coil else None,buffer_tank_temperature=38.)
    w=tm.WeatherSeries(outdoor_temps=rng.uniform(-10,8,n),humidity=rng.uniform(40,99,n))
    sp=np.where(rng.random(n)<.5,2.5,0.);dh=np.where(rng.random(n)<.3,3.,0.);dr=rng.uniform(0,.6,n)
    f=partial(m.simulate_trajectory_with_dhw,initial_state=st,space_power_schedule=sp,dhw_power_schedule=dh,weather=w,step_hours=H,dt_hours=.25,dhw_draw_rates=dr)
    a=f(trail=tm.WalkTrail()); b=d.planned_tank(m,None,f,dh,w,48.,dr,.25)
    x=float(np.max(np.abs(np.asarray(a[4])-np.asarray(b)))); worst=max(worst,x)
    cnt[p.dhw_coil_active,p.one_store]=cnt.get((p.dhw_coil_active,p.one_store),0)+1; fin&=bool(np.isfinite(a[4]).all() and np.isfinite(b).all())
    if x>1e-9: bad.append((combi,outlet,layout,coil,off,share,p.dhw_coil_active,x))
print("cases",cnt,"finite",fin); print("worst K",worst,"bad",len(bad)); [print(b) for b in bad[:20]]
