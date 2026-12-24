"""One tree's trajectories over plant cells without an outlet limit or coupling."""
import sys,json
sys.path[:0]=["tests/hastub","custom_components","tests"]
import numpy as np
from heatpump_optimizer import thermal_model as tm
cfgs=json.load(open(sys.argv[1]))
rng=np.random.default_rng(3); N=32
W=tm.WeatherSeries(outdoor_temps=np.linspace(-9,6,N),wind_speeds=np.full(N,3.),precipitation=np.zeros(N),solar_radiation=np.maximum(0,np.sin(np.linspace(-1,4,N)))*400)
out={}
for lab,cfg in cfgs.items():
    for tz in (None,True,False):
        p=tm.ThermalParameters.from_config(cfg)
        if tz is not None: p.two_zone_enabled=tz
        m=tm.ThermalModel(p); r=[]
        for buf,wood in ((38.,45.),(59.8,30.),(66.,84.)):
            s=tm.ThermalState(room_temperature=21.,slab_temperature=24.,upper_floor_temperature=21.,lower_floor_temperature=20.5,buffer_tank_temperature=buf,dhw_temperature=min(buf,50.),wood_tank_temperature=wood if p.wood_tank_volume else None,outdoor_temperature=0.)
            sp=np.abs(rng.normal(1.2,.8,N)); dw=np.where(rng.random(N)<.2,1.5,0.)
            a=m.simulate_trajectory_with_dhw(s,sp,dw,W,step_hours=np.arange(N)*.25)
            b=m.simulate_trajectory_batch(s,np.stack([sp,sp*.5]),W)
            for x in list(a)+(list(b.values()) if isinstance(b,dict) else list(b)):
                if x is not None: r.append(np.asarray(x,float).ravel())
        out[f"{lab} tz={tz}"]=np.concatenate(r).tolist()
json.dump(out,open(sys.argv[2],"w"))
print(len(out),"plants")
