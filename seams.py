import sys
sys.path[:0]=['tests','tests/hastub','custom_components']
import numpy as np
from dataclasses import replace
from datetime import datetime,timedelta,timezone
import harness, room_plant as P
from harness import FakeHass,FakeState
from heatpump_optimizer import bare_valves as bv, rooms as r, room_alloc as ra, room_law as rl, inputs as inp
U=timezone.utc
# 6-hourly rows: does the answer depend on the minute
n=0;N=0
for off in range(6):
  for m in range(60):
    for s in (0,17):
      now=datetime(2027,1,12,6,m,s,tzinfo=U); b=datetime(2027,1,12,6,tzinfo=U)-timedelta(hours=off)
      o=r.Outlook(8.,[{"datetime":(b+timedelta(hours=6*i)).isoformat(),"temperature":8.} for i in range(33)],False)
      N+=1; n+=r.coldest_ahead(o,now) is None
print(f"6-hourly rows over eight days: counted as no forecast in {n} of {N} moments")
# radiators counted twice: a thermostat and its own valve, in one slot
from heatpump_optimizer.zone_groups import ZoneActuationSlot as Z, ZoneGroupSpec as G, deserialize_zone_groups as de, serialize_zone_groups as ser
g=G("g","R",rooms=("climate.wall",),actuation_slot=Z(("climate.trv",),("number.trv_position",),"climate",1.))
print("one radiator with a wall thermostat, a TRV and the TRV's position number counts as",ra._radiators(de(ser([g]))[0]))
# a plan for a valve the limits never let close
opt,i=P.chosen(wants=(21.,21.,16.),sun=(.3,.3,4.),mode="valve"); live=np.asarray(opt.optimize(inputs=i).power_schedule)
def ahead(c): return r.Outlook(c,[{"datetime":(i.start_time+timedelta(hours=h)).isoformat(),"temperature":c} for h in range(200)],False)
B=lambda k,a=21.:rl.Thermostat(None,True,bare=rl.BareReading((rl.ValveReading(k,100.),),a,.5))
def plan(o,ii,lv,th,c,radi=None):
    with_=ra._radiators
    if radi: ra._radiators=lambda g:radi[g.group_id]
    try: p=ra.plan_rooms(o,ii,ra.Ask(lv,None,th,None,ahead(c)))
    finally: ra._radiators=with_
    return p
for name,radi in (("one radiator a room",None),("the sunny room has 3 of 5 radiators: never shut",{"g0":1,"g1":1,"g2":3})):
    p=plan(opt,i,live,(B("switch"),)*3,8.,radi); print("plan,",name,": ceilings",None if p.ceilings is None else p.ceilings[0].tolist(),"gain %.3f"%p.gain)
for c in(8.,):
  for k in ("switch","position"):
    o1,i1=P.chosen(wants=(21.,16.),sun=(.3,4.),mode="valve"); l1=np.asarray(o1.optimize(inputs=i1).power_schedule)
    for radi in (None,{"g0":1,"g1":3}):
        p=plan(o1,i1,l1,(B(k),)*2,c,radi); print("two rooms",k,radi,"ceilings",None if p.ceilings is None else p.ceilings[0].tolist(),"gain %.3f"%p.gain)
law=rl.RoomLaw(np.empty(0),np.ones(2),np.ones(2),np.ones(2,bool),rl.BareValves(np.ones(2,bool),np.zeros((1,2)),np.array([2]),np.array([1,3]),np.ones(2,bool),np.ones(2,bool)))
print("a valve with 3 of 4 radiators, room from 0.4 K under to 0.1 over its ceiling passes",[round(float(law.passes(0,np.full((2,1),21.),np.array([[19.],[a]]))[1,0]),2) for a in (20.6,20.8,20.99,21.,21.1)])
