"""Learned settings over an upgrade, a page edit and the action, per house kind.
  python learned_upgrade.py write TREE DIR   # TREE's own code learns and saves one store per house
  python learned_upgrade.py read  TREE DIR   # TREE loads them: unchanged, restarted, page edit, action
Run with TREE as cwd and PYTHONPATH=tests/hastub:tests:custom_components."""
import asyncio, json, sys, os, logging, math
sys.path[:0]=["tests","custom_components","tests/hastub"]
from harness import FakeEntry, FakeHass
from homeassistant.helpers import storage as disk
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer import const as K
BASE={"dhw_enabled":True,"solar_aperture_learning_enabled":True,K.CONF_INDOOR_TEMP_ENTITY:"sensor.i",K.CONF_OUTDOOR_TEMP_ENTITY:"sensor.o","heat_pump_power_entity":"sensor.p","buffer_tank_volume":500.0,"mixing_valve_mode":"manual"}
from heatpump_optimizer.zone_groups import ZoneGroupSpec, serialize_zone_groups
G=serialize_zone_groups(tuple(ZoneGroupSpec(f"g{k}",f"g{k}",thermal_mass_kwh_per_k=3.0+k,ua_share=1+.1*k,adjacency=((f"g{k-1}",.2),) if k else ()) for k in range(3)))
from heatpump_optimizer import presets as _P
PRE={"building_preset_enabled":True,"building_structure":_P.STRUCTURE_CONCRETE_SLAB,"building_era":list(_P.ERAS)[1],"building_foundation":_P.FOUNDATION_BASEMENT,"heated_area_m2":190.0}
CM="outdoor,35,45,55\n-15,2.4,2.0,1.7\n0,3.4,2.8,2.3\n10,4.6,3.7,3.0"
H={"one":BASE,"two":{**BASE,"two_zone_mode":"on","lower_floor_temp_entity":"sensor.l"},"groups":{**BASE,"zone_groups":G},
   "preset":{**BASE,**PRE},"preset2":{**BASE,**PRE,"two_zone_mode":"on","lower_floor_temp_entity":"sensor.l"},
   "nodhw":{**BASE,"dhw_enabled":False},"nobuffer":{**BASE,"buffer_tank_volume":0.0,"mixing_valve_mode":"none"},"plain":{"tibber_token":"x","weather_entity":"weather.h"}}
def mk(h,o={},i="u"): return Coord(FakeHass({}),FakeEntry(data=dict(h),options=dict(o),entry_id=i))
def L(c): return getattr(c,"_learned",None)
def setl(c,n):
    l=L(c)
    if l: l._apply_house_scale(1.3); l._apply_cop_scale(1.15); l.solar_aperture.update(n=float(n),scale=.6); l.house_heat_loss_samples=l.cop_samples=n
    else:
        c._apply_house_heat_loss_scale(1.3); c._apply_cop_scale(1.15); c._solar_aperture.update(n=float(n),scale=.6); c._house_heat_loss_samples=c._cop_samples=n
    t=c._dhw_learner.standby; t.apply(t.rate*1.5); t.samples=n
async def save(c): await (L(c).async_save() if L(c) else c._async_save_thermal_learning()); await c._dhw_learner.async_save_profile()
async def load(c): await (L(c).async_load() if L(c) else c._async_load_thermal_learning()); await c._dhw_learner.async_load_profile()
def reads(c):
    p=c._ctx._thermal_params; l=L(c); t=c._dhw_learner.standby
    g=[getattr(z,"ua_share",0) for z in getattr(p,"zone_groups",())]
    return dict(ua=round((p.upper_floor_heat_loss+p.lower_floor_heat_loss if p.two_zone_enabled else p.heat_loss_coefficient)*p.house_heat_loss_scale,4),hs=round(l.house_heat_loss_scale,4),hn=l.house_heat_loss_samples,cop=round(float(c._thermal_model.compute_cop(0.0)),4),cs=round(l.cop_scale,4),cn=l.cop_samples,
      sol=round(p.window_area*p.solar_heat_gain_coefficient*p.solar_orientation_factor*l.solar_aperture["scale"],4),ss=l.solar_aperture["scale"],sn=l.solar_aperture["n"],tank=round(t.rate,4),tn=t.samples)
def restore(h,o,d,i): disk._DISK.clear(); disk._DISK.update(d); c=mk(h,o,i); asyncio.run(load(c)); return c
def act(h,o,d,i):
    c=restore(h,{},d,i)
    async def no(*a,**k): pass
    c.async_request_refresh=no; asyncio.run(c.async_update_thermal_params(dict(o))); return c
mode,_,D=sys.argv[1:4]; bad=0
from heatpump_optimizer.services import SERVICE_SCHEMA_SET_THERMAL_PARAMS as SV
svc={str(k) for k in SV.schema}
for name,h in H.items():
  for n in (0,300):
    i=f"u_{name}_{n}"; f=f"{D}/{i}.json"
    if mode=="write":
        disk._DISK.clear()
        try: c=mk(h,{},i); setl(c,n); asyncio.run(save(c)); json.dump(dict(disk._DISK),open(f,"w"))
        except Exception as e: print("WRITE",name,type(e).__name__,e)
        continue
    if not os.path.exists(f): print("no store",f); continue
    d=json.load(open(f)); fresh=reads(mk(h,{},"z"))
    a=reads(restore(h,{},d,i)); d1=dict(disk._DISK); s0=dict(disk.SAVE_COUNTS); b=reads(restore(h,{},d1,i)); again=sum(disk.SAVE_COUNTS.values())-sum(s0.values())
    print(f"== {name} n={n}\n fresh   {fresh}\n upgrade {a}"); print(f" restart {'same' if a==b else b} extra_saves={again}")
    if a!=b or again: bad+=1
    p=mk(h,{},"z")._ctx._thermal_params
    for k,v in (("house_heat_loss_coefficient",p.heat_loss_coefficient*1.5),("upper_floor_heat_loss",p.upper_floor_heat_loss*1.5),("lower_floor_heat_loss",p.lower_floor_heat_loss*1.5),("window_area",p.window_area*.6),("solar_orientation_factor",.4),("heat_pump_cop_nominal",4.2),("dhw_cooling_rate",.9),("dhw_tank_volume",300.0)):
        pg=reads(restore(h,{k:v},d1,i)); again2=reads(restore(h,{k:v},dict(disk._DISK),i)); diff={x:(b[x],pg[x]) for x in pg if pg[x]!=b[x]}
        line=f"  {k}={round(v,3)} page {diff or 'nothing moves'}"
        if again2!=pg: line+=f" RESTART-DIFFERS {again2}"; bad+=1
        if k in svc:
            ac=act(h,{k:v},d1,i); ar=reads(ac); rl=reads(restore(h,{k:v},dict(disk._DISK),i))
            if ar!=pg or rl!=pg: line+=f" ACTION-DIFFERS now={ {x:(pg[x],ar[x]) for x in pg if ar[x]!=pg[x]} } reloaded={ {x:(pg[x],rl[x]) for x in pg if rl[x]!=pg[x]} }"; bad+=1
        print(line)
print("RESULT bad",bad)
