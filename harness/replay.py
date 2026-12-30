"""replay.py <tree> <plan jsonl> <substeps per 30 min> <outfile>: walk stored plans through a tree's own plant at a finer clock."""
import sys,json,os
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); tree,plans,div,out=sys.argv[1],os.path.abspath(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4])
os.chdir(tree); sys.path[:0]=['tests/hastub','tests','custom_components']
from harness import FakeEntry
from heatpump_optimizer import thermal_model as tm
cf={str(r['i']):r for r in json.load(open(H+'/cfg_base.json'))+json.load(open(H+'/hand.json'))}
with open(out,'w') as f:
  for l in open(plans):
    r=json.loads(l)
    try:
        c=cf[r['id']]; p=tm.ThermalParameters.from_config(dict(FakeEntry(data=c['cfg']).data)); m=tm.ThermalModel(p)
        h=np.arange(48)/2.; price=1.2+.6*np.sin((h-9)/24*2*np.pi)+.45*np.sin(h/5*2*np.pi)+.9*((h>=17)&(h<20))
        o=(18. if c.get('warm') else -2.)+3*np.sin((h-9)/24*2*np.pi); s=np.clip(120*np.sin((h-8.5)/7*np.pi),0,None)*((h>=8.5)&(h<=15.5))
        R=lambda a:np.repeat(np.asarray(a,float),div)
        sp=np.array(r['arrays']['power_schedule']); dw=np.array(r['arrays']['dhw_power_schedule'] or [0.]*48); vt=r['arrays']['valve_target_schedule']
        vt=None if len(vt)!=48 else R(vt)
        st=tm.ThermalState(room_temperature=21.,slab_temperature=22.,outdoor_temperature=float(o[0]),dhw_temperature=50.,dhw_hours_since_legionella=20.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=40.,wood_tank_temperature=45. if p.wood_tank_configured else None)
        w=tm.WeatherSeries(outdoor_temps=R(o),wind_speeds=np.full(48*div,3.),precipitation=np.zeros(48*div),solar_radiation=R(s))
        dr=R(m.dhw_draw_rates(h))
        t=m.simulate_trajectory_with_dhw(st,R(sp),R(dw),w,dt_hours=.5/div,step_hours=np.arange(48*div)*.5/div,dhw_draw_rates=dr,valve_targets=vt)
        tr={k:(None if t[i] is None else np.asarray(t[i],float)[::div].tolist()) for i,k in enumerate(('room','slab','upper','lower','dhw','buffer','wood'))}
        ms=dict(slab=p.slab_thermal_mass,buffer=p.buffer_tank_thermal_mass,dhw=p.dhw_tank_thermal_mass)
        ms.update(dict(upper=p.upper_floor_thermal_mass,lower=p.lower_floor_thermal_mass) if p.two_floors else dict(room=p.room_thermal_mass))
        f.write(json.dumps(dict(id=r['id'],kwh=float((sp+dw).sum()/2),cost=float((price*(sp+dw)).sum()/2),end=sum(v*tr[k][-1] for k,v in ms.items()),low=float(np.quantile(price,.25)),tr=tr))+'\n')
    except Exception as e: f.write(json.dumps(dict(id=r['id'],err=repr(e)[:200]))+'\n')
