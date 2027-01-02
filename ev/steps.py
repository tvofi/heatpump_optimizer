"""step accuracy: the plan's 15 min steps against half-minute ones, tanks, K; argv[1] tree"""
import sys,os; os.chdir(sys.argv[1]); sys.path[:0]=['tests','tests/hastub','custom_components']
import numpy as np, itertools
from dataclasses import fields
from heatpump_optimizer import thermal_model as tm, zone_groups as zg, zone_physics as zp, valve_store as vs
new='emitters_rated' in {f.name for f in fields(tm.ThermalParameters)}
def run(p,wood,parts,kw,tank):
    k=len(p.zones); s=tm.ThermalState(room_temperature=20.,upper_floor_temperature=20.,lower_floor_temperature=20.,slab_temperature=22.,buffer_tank_temperature=tank,wood_tank_temperature=wood)
    if p.zone_groups: s=zg.with_zone_temperatures(p,s,np.full(k,20.),np.full(k,22.))
    n=6*parts; r=tm.ThermalModel(p).simulate_trajectory_batch(s,np.full((1,n),kw),tm.WeatherSeries(outdoor_temps=np.full(n,-5.)),dt_hours=1/parts)
    return {x:np.asarray(r[x])[0,::parts//4] for x in ('buffer','wood','room','upper') if r.get(x) is not None}
def groups(a,b):
    return tuple(zg.ZoneGroupSpec(n,n,thermal_mass_kwh_per_k=4.,**({"emitter_kind":"slab","slab_mass_kwh_per_k":4.,"slab_transfer_kw_per_k":.6} if k=='floor' else {})) for n,k in zip('ab',(a,b)))
out=[]
for kind,(two,wood) in itertools.product(('radiators','floor'),((False,False),(True,False),(True,True))):
  for grp in (False,True):
    for vol in ((35.,100.,300.,750.) if not wood else (50.,100.,300.,750.)):
        o=dict(mixing_valve_mode='manual',max_electrical_power=5.,cop_nominal=4.,heat_loss_coefficient=.15,upper_floor_heat_loss=.075,lower_floor_heat_loss=.075,lower_floor_emitter=kind,upper_floor_emitter=kind,two_zone_enabled=two,internal_gains=0.,buffer_max_temp=70.)
        if wood: o.update(buffer_tank_volume=300.,wood_tank_volume=vol,wood_tank_configured=True,topology_layout_override='two_tank_4way')
        else: o.update(buffer_tank_volume=vol)
        if grp: o['zone_groups']=groups(kind,kind)
        p=tm.ThermalParameters(**o)
        e=[]
        for kw in (0.,2.):
            c,f=(run(p,65. if wood else None,x,kw,45.) for x in (4,120))
            e.append(max((float(np.abs(c[k]-f[k]).max()),k) for k in c))
        m=max(e); out.append((kind,'2z' if two else '1z','wood' if wood else '-','groups' if grp else '',vol,zp.nzone_substeps(p,zg.zone_arrays(p.zones),.25,wood),round(m[0],2),m[1]))
for r in out: print(*r)
