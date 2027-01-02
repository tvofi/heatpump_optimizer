"""The reviewer's own cases, one per blocking point. argv: repo."""
import sys, pathlib, asyncio, random
R=pathlib.Path(sys.argv[1]); sys.path[:0]=[str(R/p) for p in ("tests/hastub","custom_components","tests")]
import numpy as np
from types import SimpleNamespace as N
from dataclasses import replace
from datetime import datetime, timedelta
import room_plant as rp, harness
from harness import FakeHass, FakeState
from heatpump_optimizer import room_alloc as ra, room_law as rl, solve_gate as sg, away, inputs as I
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.const import CONF_PUMP_DUTY_MODE
from heatpump_optimizer.zone_solver import zone_comforts
T=ra.Thermostat; rnd=random.Random(13)
# 1. Any house, any figures, any mixture of modes: both bounds equal those at home.
opt,inp=rp.chosen((21.,21.),hours=24.); p=opt.model.params; now=inp.start_time; off=away_n=worst=0
def bounds(groups,cfg,state,widen):
    c=replace(cfg,zones=zone_comforts(groups)); c=replace(c,**away.solve_bands(c,p,state,widen)[0]); d=object.__new__(ra.Day)
    d.opt=N(config=c); d.block=np.array([0,1]); d.h=N(external_heat_kw=None); b=ra.Day._bounds(d,[np.inf]*len(groups),np.ones(len(groups),bool)); return b.low,b.high
pick=lambda *v: rnd.choice(v)
for _ in range(4000):
    day=rnd.uniform(19,23); cfg=replace(opt.config,target_temp=day,comfort_temp_day=day,comfort_temp_night=day-pick(0,1,2),min_temp=day-pick(2,3),max_temp=day+pick(1,2),
      comfort_temp_day_weekend=pick(None,day+1),comfort_temp_night_weekend=pick(None,day-1),holiday_comfort_day=pick(None,16.,day+.5),holiday_comfort_night=pick(None,15.),
      holiday_dates=pick(frozenset(),frozenset({now.date()})))
    g=[]
    for one in p.zone_groups:
        d=pick(None,rnd.uniform(16,23)); g.append(replace(one,comfort_day_c=d,comfort_night_c=None if d is None else pick(None,d-1),comfort_min_c=pick(None,(d or day)-2),
          comfort_max_c=pick(None,(d or day)+2),from_house=pick(True,False)))
    h=pick(None,.5,12.,23.,72.); cold=pick(12.,16.,20.)
    st=pick(None,away.AwayState(active=True,target_temperature=cold,setback_temperature=pick(None,cold),recovery_active=pick(True,False),hours_until_return=h,return_time=None if h is None else now+timedelta(hours=h)))
    w=pick((),(1.,),(1.5,1.)); a,b=bounds(g,cfg,None,()),bounds(g,cfg,st,w); gap=max(np.abs(a[0]-b[0]).max(),np.abs(a[1]-b[1]).max()); off+=gap>1e-9; worst=max(worst,gap)
print(f"1. 4000 random houses, away/return/recovery/economy/window/holiday mixed: bounds differ from home's in {off}, by at most {worst:.2f} K")
# 2. What reaches the law, through the product's reader and Day, for two thermostats in a group and for rooms with a thermometer beside the thermostat.
U=harness.UTC; t0=datetime.now(U); grp=p.zone_groups[0]; slot=grp.actuation_slot
def st(mode="heat",hours=0,**k): return FakeState(mode,attributes=k,last_updated=t0-timedelta(hours=hours),last_reported=t0-timedelta(hours=hours))
ok=st(temperature=21.,current_temperature=20.); G=lambda climates,rooms: replace(grp,rooms=rooms,actuation_slot=replace(slot,climate_entities=climates))
rows=(("all fresh",G(("climate.a","climate.b"),()),{"climate.a":ok,"climate.b":ok}),
 ("one of two 3 days old",G(("climate.a","climate.b"),()),{"climate.a":ok,"climate.b":st(hours=72,temperature=19.,current_temperature=20.)}),
 ("one off and without a temperature, one fresh",G(("climate.a","climate.b"),()),{"climate.a":ok,"climate.b":st("off",temperature=21.)}),
 ("no temperature, a fresh thermometer in the same room",G(("climate.a",),("sensor.x",)),{"climate.a":st(temperature=21.),"sensor.x":FakeState("20.5",attributes={"unit_of_measurement":"°C","device_class":"temperature"})}),
 ("text for a temperature",G(("climate.a",),()),{"climate.a":st(temperature=21.,current_temperature="unknown")}),
  ("separate thermometer dead (85), thermostat fresh",replace(G(("climate.a",),("sensor.x",)),sensor_entity="sensor.x"),{"climate.a":ok,"sensor.x":FakeState("85",attributes={"unit_of_measurement":"°C","device_class":"temperature"})}),
 ("nan",G(("climate.a",),()),{"climate.a":st(temperature=21.,current_temperature=float("nan"))}))
for name,g,s in rows:
    t=I.read_setpoints(I.InputReader(FakeHass(s),{}),[g])[0]
    d=ra.Day(opt,rp_h:=N(n_steps=2,step_hours=np.array([0.,.5]),external_heat_kw=None),ra.Ask(np.zeros(2),None,(t,T(None)),None))
    print(f"2. {name:52s} {tuple(t)} ours {bool(d.law.ours[0])} least-flow share {float(d.law.flow[0]):.2f}")
# 3. Failures other than a worker that raises: where does the turn go?
cfg=EntryConfig.from_mapping({CONF_PUMP_DUTY_MODE:"control"}); live=N(power_schedule=[1.0]*24,dhw_power_schedule=None)
def rec(h): return N(params=p,config=opt.config,inputs=replace(inp,start_time=inp.start_time+timedelta(hours=h)))
class O: pass
async def tell(): pass
async def good(fn,o_,i,ask): return ra.RoomPlan(i.start_time,.5,np.ones(24),None,0.,None)
async def timeout(*a): raise TimeoutError("no reply")
async def dead(*a): raise asyncio.CancelledError
async def asked(*a): sg.give_way(); await asyncio.sleep(0); await asyncio.sleep(0)
def unreadable(): raise ValueError("a state no one foresaw")
def told(): return [T(20.),T(19.)]
async def cyc(o,g,h,run,read):
    g.background_taken=False
    async with sg.what_if_time(g,30.0):
        try: await ra.review(o,g,rec(h),live,cfg,False,read,tell,run)
        except Exception: pass
        got=sg.admit_background(g,"tile") is not None
        if g.turn: g.turn.seconds=.1
    return got
async def main():
    for name,run,read in (("worker does not reply",timeout,told),("job cancelled by the worker's own end",dead,told),("another ask ends every run",asked,told),("the thermostats' reading raises",good,unreadable),("finishes",good,told)):
        o,g=O(),sg.SolveGate(); out=[await cyc(o,g,.5*k,run,read) for k in range(48)]
        print(f"3. {name:40s} tile in {sum(out)} of 48, reason {ra._SHADOWS[o].reason}")
    o,g=O(),sg.SolveGate(); hits=[]
    async def count(*a): hits.append(1); raise RuntimeError("x")
    for k in range(48*400): await cyc(o,g,.5*k,count,told)
    print("3. 400 days of failures: runs tried",len(hits))
asyncio.run(main())
