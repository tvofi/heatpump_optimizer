"""The lowest ceiling a run may give a room, against what a person wants there at home, by kind of room figure and state of the house.
Also: a stale/dead room thermometer through the product's own reader, and a dial turned up."""
import sys, pathlib
R=pathlib.Path(sys.argv[1]); sys.path[:0]=[str(R/p) for p in ("tests/hastub","custom_components","tests")]
import numpy as np
from types import SimpleNamespace as N
from dataclasses import replace
from datetime import timedelta
from unittest import mock
import room_plant as rp
from heatpump_optimizer import room_alloc as ra, away
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel
from heatpump_optimizer.zone_solver import zone_comforts
T=ra.Thermostat
opt,inp=rp.chosen((21.,21.),hours=24.)
p=opt.model.params
own=p.zone_groups
bare=tuple(replace(g,comfort_day_c=None,comfort_night_c=None,comfort_min_c=None,comfort_max_c=None) for g in own)
now=inp.start_time
S=away.AwayState
states={"home":None,"away, no return known":S(active=True,target_temperature=16.,setback_temperature=16.),
 "away, back in 12 h":S(active=True,target_temperature=16.,setback_temperature=16.,return_time=now+timedelta(hours=12),hours_until_return=12.),
 "away, back in 3 days":S(active=True,target_temperature=16.,setback_temperature=16.,return_time=now+timedelta(hours=72),hours_until_return=72.)}
def dayof(groups,state,margins=None,found=T(None),**cf):
    pp=replace(p,zone_groups=groups)
    c=replace(opt.config,target_temp=21.,comfort_temp_day=21.,comfort_temp_night=20.,min_temp=19.,max_temp=23.,zones=zone_comforts(groups),**cf)
    bands,_=away.solve_bands(c,pp,state)
    c=replace(c,**bands)
    got=[]
    i=inp if margins is None else replace(inp,limits=replace(inp.limits,min_temp_margins=np.full(48,margins)))
    with mock.patch.object(ra,"choose",lambda d,h,*a: got.append(d) or ra.Choice(h,None,0.)):
        ra.plan_rooms(HeatPumpOptimizer(ThermalModel(pp),c),i,ra.Ask(np.zeros(len(inp.forecast.prices)),None,(found,)*2,None))
    return got[0]
for kn,g in (("the room's own 21/20",own),("the house's 21/20",bare)):
    for sn,s in states.items():
        d=dayof(g,s); print(f"{kn:22s} {sn:24s} lowest ceiling {d.ceilings.low[0,0]:5.1f} highest {d.ceilings.high[0,0]:5.1f} floor of the solve, most {np.max(d.h.temp_min_bounds):5.2f}")
d=dayof(own,None,margins=.8); print("confidence margin 0.8: lowest ceiling",d.ceilings.low[0],"floor",np.max(d.h.temp_min_bounds))
tight=tuple(replace(g,comfort_min_c=21.) for g in own)
d=dayof(tight,None,margins=.8); print("the same, minimum 21 = target: lowest ceiling",d.ceilings.low[0],"floor",np.max(d.h.temp_min_bounds))
d=dayof(own,None,found=T(25.)); print("dial turned to 25: ours",d.law.ours,"ceiling between",d.ceilings.low[0],d.ceilings.high[0])
from heatpump_optimizer import inputs as I
import inspect; print(inspect.signature(I.InputReader.__init__))
