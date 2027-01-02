import sys
sys.path[:0]=['tests','tests/hastub','custom_components',__file__.rpartition('/')[0] or '.']
import numpy as np
from datetime import datetime,timedelta,timezone
import harness, room_plant as P
from heatpump_optimizer import bare_valves as bv, rooms as r, room_alloc as ra, room_law as rl
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): from stuck import V,proof,R,bv,NOW,good
H=lambda c,o=0,ra=0:bv.House(NOW,c,o,ra,good)
one=lambda o:(o.reason,o.opening_pct)
s=proof(V("a","switch",0.)); side=R(V("b","position"),over=-2.)
print("proven, shut by us, -20:",one(bv.judge(H(-20.,2,2),[R(s,is_lowered=True),side])[0]))
print("proof gone at a restart, rest kept:",one(bv.judge(H(-20.,2,2),[R(s._replace(proof=None),is_lowered=True),side])[0]))
print("proof and last order gone:",one(bv.judge(H(-20.,2,2),[R(s._replace(proof=None)),side])[0]))
print("proof, last order and yes gone:",one(bv.judge(H(-20.,2,2),[R(s._replace(proof=None,accepted=None)),side])[0]))
print("yes gone, last order kept:",one(bv.judge(H(-20.,2,2),[R(s._replace(accepted=None),is_lowered=True),side])[0]))
print("two shut rooms beside ONE radiator counted 1 / 2 / 3 times:",[sum(x.opening_pct==(0.,) for x in bv.judge(H(8.,1,n),[R(V("x","switch")),R(V("y","switch"),over=3.),])) for n in(1,2,3)],"(flow: with a third bare room open)",[sum(x.opening_pct==(0.,) for x in bv.judge(H(8.,1,n),[R(V("x","switch")),R(V("y","switch"),over=3.),R(V("z","position"),over=-2.)])) for n in(1,2,3)])
for p in([0,0,100],):pass
# plan: same house, the sunny room's valve recorded as one that may not be lowered
opt,i=P.chosen(wants=(21.,21.,16.),sun=(.3,.3,4.),mode="valve"); live=np.asarray(opt.optimize(inputs=i).power_schedule)
o=r.Outlook(8.,[{"datetime":(i.start_time+timedelta(hours=h)).isoformat(),"temperature":8.} for h in range(200)],False)
th=(rl.Thermostat(None,True,bare=rl.BareReading((rl.ValveReading("switch",100.),),21.,.5)),)*3
radi={"g0":1,"g1":1,"g2":5}; ra._radiators=lambda g:radi[g.group_id]
base=ra.plan_rooms(opt,i,ra.Ask(live,None,th,None,o)); old=ra.Day._valves
def honest(self,ask,ours):
    v=old(self,ask,ours); never=v.unproven&(2*v.radiators>v.radiators.sum()); l=v.least.copy(); l[:,never]=1.; return v._replace(least=l)
ra.Day._valves=honest; h=ra.plan_rooms(opt,i,ra.Ask(live,None,th,None,o))
f=lambda p:(None if p.ceilings is None else p.ceilings[0].tolist(),round(p.gain,3))
print("room with 5 of 7 radiators, which the rule never shuts: plan",f(base)," the same with that valve open in the plan",f(h))
