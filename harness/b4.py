import asyncio,rig
from rig import FakeState
from m1 import only
V="switch.vvc"
def t(c,h): h.states.set("switch.circ",FakeState("on"))
for n,cfg in (("hot-water pump alone",{}),("both pumps",{"space_circulation_pump_entity":"switch.circ"})):
    r=asyncio.run(rig.run(duty="off",hours=3,tune=t,cfg=cfg,behave=only(V,lambda m,s:"raise" if 105<=m<108 else None)))
    print(n,"vvc",r["every"][V],"circ",r["every"].get("switch.circ"),[l[0] for l in r["log"] if l[2]==V])
