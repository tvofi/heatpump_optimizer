"""A whole run while the house is away: which ceilings are taken; then the person is home one hour later: the room under them and without."""
import sys, pathlib
R=pathlib.Path(sys.argv[1]); sys.path[:0]=[str(R/p) for p in ("tests/hastub","custom_components","tests")]
import numpy as np
from dataclasses import replace
import room_plant as rp
from heatpump_optimizer import room_alloc as ra, room_law as rl, away
from heatpump_optimizer.emitters import nzone_start_uas
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries
from heatpump_optimizer.zone_solver import zone_comforts
from heatpump_optimizer.zone_groups import with_zone_temperatures
T=ra.Thermostat
def run(sun,start,own):
    opt,inp=rp.chosen((21.,21.,21.),hours=24.,sun=sun); p=opt.model.params
    g=p.zone_groups if own else tuple(replace(x,comfort_day_c=None,comfort_night_c=None,comfort_min_c=None,comfort_max_c=None) for x in p.zone_groups)
    p=replace(p,zone_groups=g)
    home=replace(opt.config,target_temp=21.,comfort_temp_day=21.,comfort_temp_night=20.,min_temp=19.,max_temp=23.,zones=zone_comforts(g))
    bands,_=away.solve_bands(home,p,away.AwayState(active=True,target_temperature=16.,setback_temperature=16.))
    o=HeatPumpOptimizer(ThermalModel(p),replace(home,**bands))
    i=replace(inp,state=with_zone_temperatures(p,inp.state,np.array(start),np.array(start)))
    L=np.asarray(o.optimize(inputs=i).power_schedule)
    r=ra.plan_rooms(o,i,ra.Ask(L,None,(T(None),)*3,None))
    if r.ceilings is None: return None,r.gain
    # home again: full heat for the rest of the block under the standing ceilings, or with open thermostats
    kw=np.full((1,48),p.max_electrical_power)
    out=[]
    for c in (r.ceilings,np.full_like(r.ceilings,np.inf)):
        sky=WeatherSeries(outdoor_temps=i.forecast.outdoor_temps,solar_radiation=np.zeros(48),rooms=rl.RoomLaw(c,np.array(nzone_start_uas(p)),np.ones(3),np.ones(3,bool)))
        w=o.model.simulate_trajectory_batch(with_zone_temperatures(p,i.state,np.full(3,16.5),np.full(3,16.5)),kw,sky,dt_hours=.5)
        out.append(np.round(w["zone_air"][0][:,12],2))
    return r.ceilings[::12],r.gain,out
from multiprocessing import Pool
def cell(c): return c,run(*c)
if __name__=="__main__":
    cs=[(s,t,own) for s in ((0.3,8.,.3),(0.3,15.,.3)) for t in ((16.,16.,16.),(15.,19.,15.),(14.,17.,14.)) for own in (False,True)]
    with Pool(3) as q:
        for c,r in q.imap(cell,cs): print("own figures" if c[2] else "house's figures",c[:2],*r,sep="\n   ",flush=True)
