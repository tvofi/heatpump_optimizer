"""Power control x fault x person, both trees: every state's history and every command. usage: m1.py out.json"""
import asyncio, json, sys, rig
from rig import FakeState
from heatpump_optimizer import boost
from heatpump_optimizer.const import MODE_OFF
KINDS=["switch.hp","climate.hp","input_boolean.hp"]
def st(e,v,user=None): return lambda c,h,put: put(e,v,user)
def on(k): return "heat" if k.startswith("climate") else "on"
def only(e,f): return lambda m,ent,s,d: f(m,s) if ent==e else None
def faults(k):
    o=on(k)
    def away(a,b,back=None):
        def go(c,h,put,keep={}):
            keep["v"]=h.states.get(k).state; put(k,"unavailable")
        def ret(c,h,put): put(k, back or o)
        return dict(actions={a:[go],b:[ret]})
    F={"none":{}}
    F["refuse 30-40"]=dict(behave=only(k,lambda m,s:"raise" if 30<=m<40 else None))
    F["refuse 180-195 (on)"]=dict(behave=only(k,lambda m,s:"raise" if 180<=m<195 else None))
    F["refuse 180-215 (on)"]=dict(behave=only(k,lambda m,s:"raise" if 180<=m<215 else None))
    F["refuse all"]=dict(behave=only(k,lambda m,s:"raise"))
    F["raise+arrive all"]=dict(behave=only(k,lambda m,s:"raise+arrive"))
    F["late 3"]=dict(behave=only(k,lambda m,s:("late",3)))
    F["late 12"]=dict(behave=only(k,lambda m,s:("late",12)))
    F["slow 3"]=dict(behave=only(k,lambda m,s:("slow",3)))
    F["slow 12"]=dict(behave=only(k,lambda m,s:("slow",12)))
    F["slowraise 5 30-40"]=dict(behave=only(k,lambda m,s:("slowraise",5) if 30<=m<40 else None))
    F["lose at 30"]=dict(behave=only(k,lambda m,s:"lose" if 30<=m<31 else None))
    F["hang at 30"]=dict(behave=only(k,lambda m,s:"hang" if 30<=m<31 else None))
    F["hang at 180"]=dict(behave=only(k,lambda m,s:"hang" if 180<=m<181 else None))
    F["away 28-33"]=away(28,33); F["away 28-70"]=away(28,70); F["away 178-183 back off"]=away(178,183,"off")
    F["refuse off, person off 33 on 36"]=dict(behave=only(k,lambda m,s:"raise" if 30<=m<40 else None),actions={33:[st(k,"off","u")],36:[st(k,o,"u")]})
    F["raise+arrive off, person on 32"]=dict(behave=only(k,lambda m,s:"raise+arrive" if 30<=m<31 else None),actions={32:[st(k,o,"u")]})
    F["person on 45"]=dict(actions={45:[st(k,o,"u")]}); F["person off 190"]=dict(actions={190:[st(k,"off","u")]})
    F["person off 190, refuse 180-189"]=dict(behave=only(k,lambda m,s:"raise" if 180<=m<189 else None),actions={190:[st(k,"off","u")]})
    setoff=lambda c,h,p: c.async_set_mode(MODE_OFF)
    F["Off at 33, refuse 30-32"]=dict(behave=only(k,lambda m,s:"raise" if 30<=m<33 else None),actions={33:[setoff]})
    F["Off at 33, raise+arrive 30-34"]=dict(behave=only(k,lambda m,s:"raise+arrive" if 30<=m<35 else None),actions={33:[setoff]})
    F["Off at 45"]=dict(actions={45:[setoff]})
    a=away(28,40); a["actions"][33]=[setoff]; F["Off at 33 while away 28-40"]=a
    F["Off at 45, slow valve restore 12"]=dict(behave=lambda m,e,s,d:("slow",12) if e=="number.valve" and m==45 else "raise+arrive" if e==k and m<60 else None,actions={45:[setoff]})
    F["comfort at 33, refuse 30-36"]=dict(behave=only(k,lambda m,s:"raise" if 30<=m<36 else None),actions={33:[lambda c,h,p:c.async_set_mode("comfort")]})
    F["block all at 185, refuse 185-190"]=dict(behave=only(k,lambda m,s:"raise" if 185<=m<190 else None),actions={185:[lambda c,h,p:boost.set_block(c,"all",True)]})
    F["boost at 45, refuse 45-50"]=dict(behave=only(k,lambda m,s:"raise" if 45<=m<50 else None),actions={45:[lambda c,h,p:boost.set_channel(c,"space",True)]})
    fl=dict(cfg={"heat_pump_fault_entity":"binary_sensor.fault"},states={"binary_sensor.fault":"off"})
    F["refuse 30-40 fault 33-100"]=dict(behave=only(k,lambda m,s:"raise" if 30<=m<40 else None),actions={33:[st("binary_sensor.fault","on")],100:[st("binary_sensor.fault","off")]},**fl)
    F["away 28-40 fault 33-100"]={**fl,"actions":{**away(28,40)["actions"],33:[st("binary_sensor.fault","on")],100:[st("binary_sensor.fault","off")]}}
    return F
if __name__=="__main__":
    out={}
    for k in KINDS:
        for duty in ("off","control"):
            for n,kw in faults(k).items():
                try: r=asyncio.run(rig.run(kind=k,duty=duty,hours=5,**kw)); r.pop("after",None)
                except Exception as e: r={"ERR":repr(e)[:300]}
                out[f"{k} | {duty} | {n}"]=r
    json.dump(out,open(sys.argv[1],"w"),default=str)
