import os,sys; os.environ['PKG']=os.environ['HOME']+'/w/v/base'; sys.argv=['x','0','1']
sys.path.insert(0,os.environ['HOME']+'/w'); from eq import *
from collections import Counter
# excess exactly on the certified bound, per circuit, hottest node as its own temperature: is sure*share <= min(share*ua, mass/dt)?
def bad(p,dt):
    L=vs.direct_limits(p,dt); c=zp.zone_circuits(p,1.); z=zg.zone_arrays(p.zones); pl=z.heated if c.places is None else c.places
    return [(round(float(sh*L.sure*dt/ms),3)) for sh,ms in zip(c.share,c.masses) if sh*L.sure>(sh*L.ua if sh*L.ua*dt<=ms else ms/dt)*(1+1e-12)]
cn=Counter()
for seed in range(3000):
    p=replace(plant(np.random.default_rng(seed)),mixing_valve_mode='none')
    kind='groups' if p.nzone_active else ('mixed' if any(len(e)>1 for _,e in p.zone_emitters) else 'single')
    light=min(z.thermal_mass_kwh_per_k for z in p.zones)<1
    cn[(kind,'light' if light else 'heavy',bool(bad(p,1.0)))]+=1
print(cn)
for area_kw,mass in ((5,2.),(5,4.),(12,2.),(12,4.),(12,8.)):
  for two in (False,True):
    k=dict(max_electrical_power=float(area_kw),room_thermal_mass=mass,upper_floor_thermal_mass=mass/2,lower_floor_thermal_mass=mass/2,two_zone_enabled=two)
    mix=(em.Emitter(em.EMITTER_RADIATORS),em.Emitter(em.EMITTER_FLOOR))
    k['zone_emitters']=(('upper',mix),('lower',mix)) if two else (('house',mix),)
    p=tm.ThermalParameters(**k); print(area_kw,mass,two,'ua',round(vs.direct_limits(p,1.).ua,2),[(dt,bad(p,dt)) for dt in (.25,.5,1.)])
