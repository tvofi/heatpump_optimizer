"""Persistent failure of the room run: does the price tile behind it ever get its turn? Changed room list: does a kept plan fit?"""
import sys, pathlib, asyncio
R=pathlib.Path(sys.argv[1]); sys.path[:0]=[str(R/p) for p in ("tests/hastub","custom_components","tests")]
import numpy as np
from types import SimpleNamespace as N
from dataclasses import replace
from datetime import timedelta
import room_plant as rp
from heatpump_optimizer import room_alloc as ra, solve_gate as sg
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.const import CONF_PUMP_DUTY_MODE
cfg=EntryConfig.from_mapping({CONF_PUMP_DUTY_MODE:"control"})
opt,inp=rp.chosen()
live=N(power_schedule=[1.0]*24,dhw_power_schedule=None)
class O: pass
def rec(h): return N(params=opt.model.params,config=opt.config,inputs=replace(inp,start_time=inp.start_time+timedelta(hours=h)))
T=ra.Thermostat
async def cyc(o,g,h,run):
    g.background_taken=False; tile=[]
    async def tell(): pass
    async with sg.what_if_time(g,30.0):
        await ra.review(o,g,rec(h),live,cfg,False,lambda:[T(20.),T(19.)],tell,run)
        tile.append(sg.admit_background(g,"tile") is not None)
        if g.turn: g.turn.seconds=.1
    return tile[0]
async def main():
    async def bad(*a): raise RuntimeError("worker cannot start")
    async def good(fn,o_,i,ask): return ra.RoomPlan(i.start_time,.5,np.ones(24),None,0.,None)
    for name,run in (("run always fails",bad),("run finishes",good)):
        o,g=O(),sg.SolveGate()
        out=[await cyc(o,g,.5*k,run) for k in range(48)]
        s=ra._SHADOWS.get(o)
        print(name,": tile admitted in",sum(out),"of 48 half-hour cycles; reason",s.reason,"diag",ra.diagnostics_view(o,opt.model.params.zone_groups))
asyncio.run(main())
# kept plan, other number of rooms
a,b=rp.chosen((21.,17.5)),rp.chosen((21.,17.5,20.))
def plan(x,last): 
    o,i=x; L=np.asarray(o.optimize(inputs=i).power_schedule)
    return ra.plan_rooms(o,i,ra.Ask(L,None,(T(None),)*len(o.model.params.zone_groups),last))
pa,pb=plan(a,None),plan(b,None)
print("taken",pa.ceilings is not None,pb.ceilings is not None)
fake=lambda p,K:replace(p,ceilings=np.full((24,K),22.0))
for nm,x,l in (("2 kept, 3 now",b,fake(pa,2)),("3 kept, 2 now",a,fake(pb,3))):
    try: r=plan(x,l); print(nm,"ok",None if r.ceilings is None else r.ceilings.shape)
    except Exception as e: print(nm,type(e).__name__,e)
