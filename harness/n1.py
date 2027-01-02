"""Houses where every call lands, drawn by this reviewer (seed 1251, people and boosts in them): the full command log. usage: n1.py <n> <out.json>  (cwd = tree)"""
import asyncio, json, random, sys, rig
from rig import FakeState
from heatpump_optimizer import boost
N=int(sys.argv[1]); out={}
F=lambda v,lo,hi,st,u: FakeState(v,unit=u,attributes={"min":lo,"max":hi,"step":st})
cl=lambda: FakeState("heat",attributes={"temperature":22.0,"current_temperature":20.0,"min_temp":15,"max_temp":30,"target_temp_step":0.5})
V={"number":({}, {"number.valve":F("22.0",15,30,0.5,"°C")}),"climate":({"mixing_valve_write_entity":"climate.valve"},{"climate.valve":cl()}),"flow":({"mixing_valve_write_target_kind":"flow"},{"number.valve":F("30",15,55,0.5,"°C")})}
H=[{},{"buffer_tank_volume":750.0,"space_circulation_pump_entity":"switch.circ"},{"space_circulation_pump_entity":"switch.circ"},{"combi_store":True,"buffer_tank_volume":500.0},{"two_zone_mode":"on"},{"frost_hold":True}]
for i in range(N):
    r=random.Random(f"1251-{i}"); k=r.choice(["switch.hp","climate.hp","input_boolean.hp"]); v=r.choice(list(V)); h=r.choice(H); d=r.choice(("off","control"))
    duties="".join(x*r.choice((1,2,3,5)) for x in r.choices("ds-sb-",k=30))[:40]; iv=r.choice((15,30,60)); o="heat" if k.startswith("climate") else "on"
    vt=[r.choice((20.0,21.5,24.0)) for _ in range(400)]; dp=[float(r.choice((-2,0,1,3))) for _ in range(400)]
    acts={}
    if i%3==1: acts[r.randrange(40,170)]=[lambda c,hh,p: boost.set_channel(c,"space",True)]
    if i%3==2: acts[r.randrange(40,170)]=[lambda c,hh,p,k=k,val=r.choice((o,"off")),u=r.choice((None,"u")): p(k,val,u)]
    def tune(co,ha):
        x=co._optimization_result; n=len(x.timestamps); x.valve_target_schedule=vt[:n]; x.displace_schedule=dp[:n]
        for e,s in V[v][1].items(): ha.states.set(e,s)
        ha.states.set("switch.circ",FakeState("on"))
    try: x=asyncio.run(rig.run(kind=k,duty=d,hours=3,duties=duties,interval=iv,cfg={**V[v][0],**h},tune=tune,actions=acts)); x=[x["log"],x["switch"]]
    except Exception as e: x="ERR "+repr(e)[:200]
    out[f"{i} {k} {v} {h} {d} {iv} {sorted(acts)}"]=x
json.dump(out,open(sys.argv[2],"w"))
