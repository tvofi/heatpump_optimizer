"""The design reviewer's probe of P4: python3 two_boundary_probe.py <root> one|two|slow|release|unload (the entry's real shutdown, begun in the call). Clock starts at minute 14:50 of T0; ticks run inside slow calls."""
import asyncio,json,os,sys
from datetime import timedelta
root=os.path.abspath(sys.argv[1]);sys.path[:0]=[root+"/tests/hastub",root+"/tests",root+"/custom_components"];os.chdir(root)
import plants as P
from dataclasses import replace
from harness import FakeEntry
from heatpump_optimizer import pump_arbiter as pa
from heatpump_optimizer.optimizer import HeatPumpOptimizer
T0,dt=P._R11AR_T0,P._r11ar_dt
D=[2.0,9.0,5.0,5.0];V=[20.0,18.0,19.0,19.0];F={2.0:40.0,9.0:60.0,5.0:50.0}
want=lambda s:{"mqtt:ecl110/displace/set":D[s],"mqtt:ecl110/command":D[s],"number.offset":D[s],"number.valve":V[s],"number.freq":F[D[s]]}
def value(d):
    v=d.get("value",d.get("payload"))
    if isinstance(v,str) and v.startswith("{"): v=json.loads(v)["command"]["displace"]
    return float(v) if v is not None else None
UNLOAD=sys.argv[2]=='unload'
async def run(jump,every=0,only=None,release=None,on=(True,)*4,horizon=60,tick_in_call=True):
    hass,cfg=P._r11ar_hass(),P._r11ar_config()
    c=P._r11ar_coord(hass,FakeEntry(data=cfg,entry_id="a"+str(jump)+str(every)+str(release)));c._mode=P._R11AR_AUTO
    plan=replace(P._r11ar_plan("ssss"),displace_schedule=D,heat_pump_on_schedule=list(on),power_schedule=[1.5 if o else 0.0 for o in on],valve_target_schedule=V)
    c._freq_map.recommend=lambda *_a,**_k:F.get((c._current_action or {}).get("displace_value"),40.0)
    sent=[];inner=hass.services.async_call;n={"c":0};held=pa.state_for(c);end=[None];after=[];down=[]
    async def advance(to):
        while dt.now()<to:
            nxt=min(to,(dt.now()+timedelta(minutes=1)).replace(second=1,microsecond=0)); dt.freeze(nxt)
            if tick_in_call and held.wiring is not None and nxt.second==1: await pa.supply_tick(held,held.wiring)
    async def call(domain,service,data=None,**kw):
        n["c"]+=1;i=n["c"];key=P._r11ar_key(data)
        rec=[dt.now(),key,{"turn_on":1.0,"turn_off":0.0}.get(service,value(data or {})),None];sent.append(rec)
        if c._entry_released and asyncio.current_task() not in down: after.append(key)
        if i in jump and dt.now()<T0+timedelta(minutes=jump[i]): await advance(T0+timedelta(minutes=jump[i],seconds=1))
        elif every and dt.now()<T0+timedelta(minutes=horizon) and (only is None or key==only): await advance(dt.now()+timedelta(seconds=every))
        if release==i and UNLOAD: down.append(asyncio.create_task(c.async_shutdown())); [await asyncio.sleep(0) for _ in range(50)]
        elif release==i: c._entry_released=True
        out=await inner(domain,service,data,**kw); rec[3]=dt.now()
        P._r11ar_settle(hass); return out
    hass.services.async_call=call
    dt.freeze(T0+timedelta(minutes=14,seconds=50))
    c._optimization_result,c._last_optimization=plan,dt.now()
    c._cut_action(HeatPumpOptimizer(c._thermal_model,c._ctx._opt_config))
    held.supply=(T0,True)
    await c._actuate_plan(); end[0]=dt.now()
    if down: await asyncio.wait_for(down[0],10)
    m=int((dt.now()-T0).total_seconds()//60)+1
    while m<horizon:
        m=max(m,int((dt.now()-T0).total_seconds()//60)+1)
        dt.freeze(T0+timedelta(minutes=m,seconds=1)); c._last_optimization=dt.now()
        if held.wiring is not None and not c._entry_released: await pa.supply_tick(held,held.wiring)
        P._r11ar_settle(hass); m+=1
    mins=lambda t:round((t-T0).total_seconds()/60,1)
    wrong={}
    for k in want(0):
        rows=[(mins(t1 or t),v) for t,q,v,t1 in sent if q==k]
        bad=0
        if k=='number.offset': continue  # slewed: three K a write, so the plan's value is not what it should send
        for x in range(16,min(horizon,45)):
            s=x//15; cur=[v for t,v in rows if t<=x]
            if cur and cur[-1]!=want(s)[k]: bad+=1
        wrong[k.split(":")[-1]]=bad
    sw=[(mins(t),v) for t,q,v,_ in sent if q=="switch.hp"]
    if os.environ.get("SHOW"): print([(mins(t),v) for t,q,v,_ in sent if q=="number.offset"])
    return {"end":mins(end[0]),"calls":n["c"],"wrong_minutes_16_44":wrong,"switch":sw,"after_release":after}
async def main():
    k=sys.argv[2]
    if k=="two":
        for i in range(5,11):
            for j in range(i+1,17):
                r=await run({i:15,j:30}); w=r["wrong_minutes_16_44"]; print(i,j,r["end"],max(w.values()),w)
    if k=="slow":
        for e in (50,90,180): print("every",e,json.dumps(await run({},every=e)))
        for e in (50,90,180): print("every, step1 off",e,json.dumps(await run({},every=e,on=(True,False,False,False))))
        for i in range(1,5): print("call",i,"2 min, step1 off",json.dumps(await run({i:17},on=(True,False,False,False))))
    if k=="one":
        for ent in ("select.pump_mode","number.dhw_set","number.water_set","switch.hp","mqtt:ecl110/displace/set","number.offset","number.freq","number.valve"):
            for e in (60,300,600):
                r=await run({},every=e,only=ent,on=(True,False,False,False)); w=r["wrong_minutes_16_44"]; print(ent,e,"end",r["end"],"calls",r["calls"],"wrong",[w[x] for x in ("ecl110/displace/set","ecl110/command","number.freq","number.valve")],"off",[a for a,v in r["switch"] if v==0.0])
    if k in ("release","unload"):
        for i in range(1,11): print("release in call",i,"at the boundary",(await run({i:15},release=i))["after_release"],"| no boundary",(await run({},release=i))["after_release"])
asyncio.run(main())
