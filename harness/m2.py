"""Each output x fault, both trees. usage: m2.py out.json"""
import asyncio, json, sys, rig
from rig import FakeState
from m1 import st, only
def tune(valve=None,disp=None,states=None):
    def t(c,h):
        r=c._optimization_result; n=len(r.timestamps)
        hour=lambda i:(i//4)%2
        r.valve_target_schedule=[20.0 if hour(i) else 24.0 for i in range(n)]
        r.displace_schedule=[3.0 if hour(i) else 0.0 for i in range(n)]
        for k,v in (states or {}).items(): h.states.set(k,v)
    return t
CL={"climate.valve":FakeState("heat",attributes={"temperature":22.0,"current_temperature":20.0,"min_temp":15,"max_temp":30,"target_temp_step":0.5})}
T={"valve":("number.valve","21"),"vvc":("switch.vvc","on"),"freq":("number.freq","70"),"curve":("number.offset","0"),
   "curve persistent":("number.offset","0"),"mqtt set":("mqtt:ecl110/displace/set","0"),"mode":("select.pump_mode","Heating"),"dhw set":("number.dhw_set","50"),"space set":("number.water_set","30")}
def faults(e,back):
    W=lambda a,b,h: only(e,lambda m,s:h if a<=m<b else None)
    F={"none":{},"refuse 55-70":dict(behave=W(55,70,"raise")),"refuse 120-200":dict(behave=W(120,200,"raise")),"refuse all":dict(behave=W(0,999,"raise")),
       "raise+arrive all":dict(behave=W(0,999,"raise+arrive")),"late 3":dict(behave=W(0,999,("late",3))),"late 20":dict(behave=W(0,999,("late",20))),
       "slow 4":dict(behave=W(0,999,("slow",4))),"slowraise 4 all":dict(behave=W(0,999,("slowraise",4))),"slowraise 9 from 50":dict(behave=W(50,999,("slowraise",9))),
       "lose 60-62":dict(behave=W(60,62,"lose")),"lose all":dict(behave=W(0,999,"lose")),"hang at 60":dict(behave=W(60,62,"hang"))}
    if "." in e:
        for a,b,v in ((58,63,back),(58,80,back),(90,95,back)):
            F[f"away {a}-{b} back {v}"]=dict(actions={a:[st(e,"unavailable")],b:[st(e,v)]})
        F["person 70"]=dict(actions={70:[st(e,back,"u")]}); F["knob 70"]=dict(actions={70:[st(e,back)]})
        F["refuse 60-66 person 63"]=dict(behave=W(60,66,"raise"),actions={63:[st(e,back,"u")]})
        F["off 66 refuse 60-65"]=dict(behave=W(60,65,"raise"),actions={66:[lambda c,h,p:c.async_set_mode("off")]})
        F["off 66 refuse 60-75"]=dict(behave=W(60,75,"raise"),actions={66:[lambda c,h,p:c.async_set_mode("off")]})
    if e.startswith("number."):
        F["clamps"]=dict(behave=lambda m,x,s,d:("as",int(float(d["value"]))-1) if x==e else None)
    return F
if __name__=="__main__":
    out={}
    for t,(e,back) in T.items():
        cfg={"heat_curve_target_kind":"persistent"} if t=="curve persistent" else {"heat_curve_target_kind":"offset"}
        if t.startswith("curve"): cfg.update(ecl110_displace_set_topic="",ecl110_command_topic="")
        for duty in (("control",) if t in ("mode","dhw set","space set") else ("off",)):
            for n,kw in faults(e,back).items():
                try: r=asyncio.run(rig.run(duty=duty,hours=7,tune=tune(),cfg=dict(cfg),**kw)); r.pop("after",None)
                except Exception as x: r={"ERR":repr(x)[:300]}
                out[f"{t} | {n}"]=dict(r,target=e)
    json.dump(out,open(sys.argv[1],"w"),default=str)
