"""The other outputs the delta gives an ``asked``: valve and both circulation pumps, calls that hang or take 3 minutes. usage: d4.py (cwd = tree)"""
import asyncio, rig
from rig import FakeState
def both(c,h):
    h.states.set("switch.circ",FakeState("on")); r=c._optimization_result; n=len(r.timestamps); r.valve_target_schedule=[20.0+(i//4)%3*2 for i in range(n)]
CF={"space_circulation_pump_entity":"switch.circ"}
for e in ("number.valve","switch.vvc","switch.circ"):
    for how in ("hang",("slow",3),"raise+arrive"):
        r=asyncio.run(rig.run(hours=4,tune=both,cfg=CF,behave=lambda m,x,s,d:how if x==e and m>=30 else None))
        print(f"{e:13} {how!s:14} n={len([l for l in r['log'] if l[2]==e])} at {[l[0] for l in r['log'] if l[2]==e]} {r['every'][e]}",flush=True)
