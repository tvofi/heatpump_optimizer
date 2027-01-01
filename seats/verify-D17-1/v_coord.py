"""verify-D17-1, own coordinator harness: entries are written as data (no finder rig), real coordinator cycles, solve inline.
Run from the baseline root: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py <group>
groups (metric):
 hybrid  s1-01: steps of the 24 h plan whose hot-water draw differs between "It makes the hot water" on and off; kWh; freeze facts
 circ    s1-02: over a day at 18 C outdoors with no heat-curve output, cycles in which the relay was ever switched off
 lift    s1-03: planned space kWh, one solve from one identical state, room lift on less off, room and house at target
 lift2   s1-03: cells of 4 outdoor x 2 room temperatures whose published lift is off the documented one by > 0.15 C
 rescue  s1-04: rescues on the store's disk after an orderly async_shutdown and a new coordinator, by outdoor temperature
 omit    s1-05: plan kWh when an obedient reply (no targets) is saved over zones stored at 23/22 C
 wood    s2-72: planned kWh with the leaked probes (65/55 C) less without, furnace answered no
 rated   s1-72: 24 h plan kWh with a stove at rated 0 / 2 kW / capped at 2 kW
 cop     s1-73: full cycles, unmocked running signal, hot-water run; recorded COP by what the heat meter reads
 loop    s2-01: closed loop, 24 h, 1.5 kW pump (v_loop.log: first run, 5 kW pump default, lag .8), three plants (lag per half hour, outdoor C), the radiator loop's return follows the commanded heat; heat delivered and lowest room
"""
import vcommon as V, asyncio, sys, json, math, traceback
from datetime import datetime, timedelta, timezone
from unittest import mock
from concurrent.futures import ProcessPoolExecutor
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage
from heatpump_optimizer import const as C, coordinator as cm, pump_schedule, room_source
from heatpump_optimizer.optimizer import optimize_in_process
T0=datetime(2026,1,15,6,tzinfo=timezone.utc)
BASE={C.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",C.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor"}
U={"power":("kW","power"),"temp":("°C","temperature")}
def fs(v,t,kind="temp"):
    if isinstance(v,FakeState): return FakeState(v.state,attributes=v.attributes,last_updated=t)
    if isinstance(v,tuple): v,kind=v
    a={} if kind=="plain" else dict(zip(("unit_of_measurement","device_class"),U[kind]))
    if kind=="select": a={}
    return FakeState(str(v),attributes=a,last_updated=t)
class House:
    def __init__(s,cfg,states,out=-3.0,eid="v",fresh=True):
        if fresh: storage._reset_store_disk()
        s.h=FakeHass(); s.cfg={**BASE,**cfg}; s.st={"sensor.indoor":21.0,"sensor.outdoor":out,**states}; s.out=out; s.e=FakeEntry(data=s.cfg,entry_id=eid); s.h.config_entries.entries.append(s.e); s.c=None
    def put(s,t):
        for k,v in s.st.items(): s.h.states.set(k,fs(v,t))
    def boot(s,t):
        dt_util.freeze(t); s.put(t)
        async def go():
            keep=s.h.async_create_task; s.h.async_create_task=lambda co,*a,**k: asyncio.get_running_loop().create_task(co)
            try: c=cm.HeatPumpOptimizerCoordinator(s.h,s.e)
            finally: s.h.async_create_task=keep
            for _ in range(20):
                r=[x for x in asyncio.all_tasks() if x is not asyncio.current_task()]
                if not r: break
                await asyncio.wait(r,timeout=.5)
            return c
        s.c=asyncio.run(go())
        async def no(*a,**k): return None
        for n in ("_fetch_tibber_prices","_fetch_weather_forecast","_fetch_solar_forecast"): setattr(s.c,n,no)
        return s
    def cycle(s,t):
        dt_util.freeze(t); s.put(t); h0=t.replace(minute=0)
        s.c._prices=[{"total":round(.6+.5*((h0.hour+i)%12)/12,4),"starts_at":(h0+timedelta(hours=i)).isoformat(),"level":"NORMAL"} for i in range(-2,48)]
        s.c._weather_forecast=[{"datetime":(h0+timedelta(hours=i)).isoformat(),"temperature":s.out,"wind_speed":3.0,"precipitation":0.0,"humidity":85.0} for i in range(48)]
        async def inl(h,o,i): return optimize_in_process(o,i)
        async def go(): return await s.c._async_update_data()
        with mock.patch.object(cm,"_await_optimize",inl): return asyncio.run(go())
def kwh(d,k="space_power"): return round(sum(x or 0 for x in d["horizon"][k])/4,2)
step=lambda i:T0+timedelta(minutes=30*i)
DH={C.CONF_DHW_ENABLED:True,C.CONF_DHW_TANK_VOLUME:200.0,C.CONF_DHW_TEMP_ENTITY:"sensor.dhw"}
def hybrid(a):
    owns,tank,dhw_on,cost=a
    H=House({**DH,C.CONF_DHW_ENABLED:dhw_on,"mixing_valve_mode":"manual","mixing_valve_target":21.0,"buffer_tank_volume":750.0,"buffer_tank_temp_entity":"sensor.buf","hybrid_source_enabled":True,"hybrid_source_cost":cost,"hybrid_source_owns_dhw":owns},{"sensor.dhw":tank,"sensor.buf":45.0}).boot(T0)
    H.cycle(T0); d=H.cycle(step(1)); return [round(x or 0,3) for x in d["horizon"]["dhw_power"]],kwh(d,"dhw_power"),d["hybrid_source"],round(d["predicted_cost"],2)
def g_hybrid(ex):
    K=[(o,t,True,.3) for t in (42.,50.,55.) for o in (False,True)]+[(True,42.,False,.3)]; r=dict(zip(K,ex.map(hybrid,K)))
    for k in K: print(k,r[k][1],r[k][2],r[k][3])
    for t in (42.,50.,55.):
        a,b=r[(False,t,True,.3)],r[(True,t,True,.3)]; print(f"RESULT s1_01_steps_changed_by_option_tank{t:.0f}={sum(abs(x-y)>.01 for x,y in zip(a[0],b[0]))} of {len(a[0])}"); print(f"RESULT s1_01_pump_dhw_kwh_on_tank{t:.0f}={b[1]} (off {a[1]})")
    print(f"RESULT s1_01_pump_dhw_kwh_when_dhw_disabled_by_hand={r[K[-1]][1]}")
def circ(a):
    out,indoor,curve,fix=a; cfg={"space_circulation_pump_entity":"switch.circ"}; st={"switch.circ":("on","plain")}
    if curve: cfg["heat_curve_displace_entity"]="number.curve"; st["number.curve"]=FakeState("0",attributes={"min":-5,"max":5,"step":.5,"unit_of_measurement":"°C"})
    H=House(cfg,{**st,"sensor.indoor":indoor},out=out).boot(T0); real=pump_schedule.space_pump_follows; off=0; idle=0; why={}
    def f(result,action,*a,**k):
        if fix: action={**action,"displace_value":0.0}
        on,w=real(result,action,*a,**k); why[w]=why.get(w,0)+1; return on,w
    with mock.patch.object(pump_schedule,"space_pump_follows",f):
        for i in range(0,24,2):
            n=len(H.h.services.calls); d=H.cycle(step(i)); idle+=max(x or 0 for x in d["horizon"]["space_power"][:2])<.05
            off+=any(x[1]=="turn_off" and "circ" in str(x[2]) for x in H.h.services.calls[n:]); 
            for x in H.h.services.calls[n:]:
                if "circ" in str(x[2]) and x[1] in("turn_on","turn_off"): H.st["switch.circ"]=(x[1][5:],"plain")
    return idle,H.st["switch.circ"][0],off,why
def g_circ(ex):
    K=[(18.,23.,False,False),(18.,23.,False,True),(10.,22.5,False,False),(10.,22.5,False,True),(18.,23.,True,False),(-3.,19.1,False,True)]
    for k,r in zip(K,ex.map(circ,K)): print("out,indoor,curve,fix",k,r); print(f"RESULT s1_02_switch_off_writes_out{k[0]:.0f}_in{k[1]}_curve{int(k[2])}_fix{int(k[3])}={r[2]} (idle {r[0]} of 12)")
ZG=lambda day=None,night=None:[{"group_id":"a","label":"A","rooms":[],"ua_share":80.,"emitter_share":80.,"emitter_kind":"slab","solar_share":80.,"area_share":80.,"exposure_factor":1.0,"from_house":True,**({"comfort_day_c":day,"comfort_night_c":night} if day else {})},
  {"group_id":"b","label":"B","rooms":["climate.r"],"ua_share":60.,"emitter_share":60.,"emitter_kind":"direct","solar_share":60.,"area_share":60.,"exposure_factor":1.0,"from_house":True,**({"comfort_day_c":day,"comfort_night_c":night} if day else {})}]
def lift(a):
    on,zoned,room,n=a; cl=FakeState("heat",attributes={"current_temperature":room,"temperature":21.0,"hvac_action":"idle"})
    H=House({"room_temperature_entities":["climate.r"],"room_lift_enabled":True,**({"zone_groups":ZG()} if zoned else {})},{"climate.r":cl}).boot(T0+timedelta(hours=2)); o=[]
    for i in range(n): d=H.cycle(step(4+i))
    if not on: H.e.data["room_lift_enabled"]=False; H.e.options={**(H.e.options or {}),"room_lift_enabled":False}; 
    d=H.cycle(step(4+n)) if on else None
    if not on:
        from heatpump_optimizer import rooms; real=rooms.gate
        with mock.patch.object(rooms,"gate",lambda **k: real(**{**k,"enabled":False})): d=H.cycle(step(4+n))
    zt=H.c._current_state.zone_temperatures; return d["rooms"]["lift"]["size"],[round(x,2) for x in zt] if zt else None,kwh(d),round(d["predicted_cost"],2)
def g_lift(ex):
    K=[(o,z,r,n) for n in (2,5) for z,r in ((True,21.),(True,19.5),(False,21.)) for o in (True,False)]; R=dict(zip(K,ex.map(lift,K)))
    for k in K: print("on,zoned,room,cycles",k,R[k])
    for n in (2,5):
        for z,r in ((True,21.),(True,19.5),(False,21.)): a,b=R[(True,z,r,n)],R[(False,z,r,n)]; print(f"RESULT s1_03_lift_zoned{int(z)}_room{r}_cycle{n}={a[0]} C, extra plan {a[2]-b[2]:.2f} kWh")
def lift2(a):
    out,room,zoned=a; cl=FakeState("heat",attributes={"current_temperature":room,"temperature":21.0,"hvac_action":"idle"})
    H=House({"room_temperature_entities":["climate.r"],"room_lift_enabled":True,**({"zone_groups":ZG()} if zoned else {})},{"climate.r":cl},out=out).boot(T0+timedelta(hours=2))
    for i in range(6): d=H.cycle(step(4+i))
    zt=H.c._current_state.zone_temperatures; return d["rooms"]["lift"]["size"] or 0.0,[round(x,2) for x in zt] if zt else None
def g_lift2(ex):
    """lift published against the documented one: clip(room's shortfall - the house sensor's (0), 0, 1)"""
    K=[(o,r,z) for o in (-10.,-3.,5.,12.) for r in (21.,20.3) for z in (True,False)]; w={True:0,False:0}
    for k,r in zip(K,ex.map(lift2,K)): e=min(max(21.-k[1],0),1.); bad=abs(r[0]-e)>.15; w[k[2]]+=bad; print("out,room,zoned",k,"lift",r[0],"documented",round(e,2),"zone model",r[1],"WRONG" if bad else "")
    print(f"RESULT s1_03_lift_wrong_zoned={w[True]} of 8"); print(f"RESULT s1_03_lift_wrong_unzoned={w[False]} of 8")
def rescue(a):
    out,days,orderly=a; H=House({C.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY:"binary_sensor.boost","immersion_feedback_enabled":True,**DH},{"sensor.dhw":48.0,"binary_sensor.boost":("off","plain")},out=out).boot(T0)
    for i in range(days*24):
        H.st["binary_sensor.boost"]=("on" if i%24==2 else "off","plain"); H.st["sensor.dhw"]=48-(i%6); H.st["sensor.indoor"]=21+.1*((i%7)-3); H.cycle(T0+timedelta(hours=i))
    b=len(H.c._immersion_events); t=T0+timedelta(hours=days*24)
    if orderly: asyncio.run(H.c.async_shutdown())
    H.h.states.set("binary_sensor.boost",fs(("off","plain"),t)); H.boot(t); return b,len(H.c._immersion_events),H.c._immersion_dhw_margin(t)
def g_rescue(ex):
    K=[(5.,2,True),(12.,2,True),(18.,2,True),(22.,2,True),(18.,2,False)]
    for k,r in zip(K,ex.map(rescue,K)): print("out,days,orderly",k,r); print(f"RESULT s1_04_lost_out{k[0]:.0f}_orderly{int(k[2])}={r[0]-r[1]} of {r[0]}")
def omit(a):
    z=ZG(*a) if a else ZG(); H=House({"room_temperature_entities":["climate.r"],"zone_groups":z},{"climate.r":FakeState("heat",attributes={"current_temperature":21.,"temperature":21.})}).boot(T0); d=H.cycle(T0); return kwh(d),round(d["predicted_cost"],2)
def g_omit(ex):
    K=[(23.,22.),(21.,19.),(18.,16.),None]
    for k,r in zip(K,ex.map(omit,K)): print("targets",k,r); print(f"RESULT s1_05_plan_kwh_targets_{k and k[0]}={r[0]}")
def wood(a):
    probes,enabled=a; H=House({**DH,"wood_furnace_enabled":enabled,**({"wood_tank_top_entity":"sensor.wt","wood_tank_bottom_entity":"sensor.wb"} if probes else {})},{"sensor.dhw":45.0,"sensor.wt":65.0,"sensor.wb":55.0}).boot(T0); H.cycle(T0); d=H.cycle(step(1))
    return kwh(d),kwh(d,"dhw_power"),round(d["predicted_cost"],2),H.c._thermal_params.topology_layout,bool(getattr(H.c._thermal_params,"wood_tank_configured",None))
def g_wood(ex):
    K=[(False,False),(True,False)]; R=list(ex.map(wood,K))
    for k,r in zip(K,R): print("probes,furnace",k,r)
    print(f"RESULT s2_72_plan_change_from_leaked_probes={abs(R[0][0]-R[1][0])+abs(R[0][1]-R[1][1]):.2f} kWh")
def rated(a):
    kw,cap,coeff=a; H=House({"room_source_a_kind":"stove","room_source_a_surface_entity":"sensor.srf","room_source_a_surface_coeff":coeff,"room_source_a_decay_hours":1.0,"room_source_a_rated_kw":kw},{"sensor.srf":70.0}).boot(T0); real=room_source.slot_forecast
    def f(sp,st,n,dt):
        if cap and sp.stored and sp.rated_kw>0: return room_source._stored_forecast(sp,st,min(sp.rated_kw,st.release_kw),n,dt)
        return real(sp,st,n,dt)
    with mock.patch.object(room_source,"slot_forecast",f): H.cycle(T0); d=H.cycle(step(1))
    s=room_source.states_for(H.c)["a"]; return kwh(d),round(d["predicted_cost"],2),round(s.release_kw,2)
def g_rated(ex):
    from dataclasses import replace
    sp0=[x for x in room_source.specs({"room_source_a_kind":"stove","room_source_a_surface_entity":"s","room_source_a_rated_kw":2.0})][0]; bad=tot=0
    for rk in (1,2,4,8):
        for rel in (.5,2,5,10):
            sp=replace(sp0,rated_kw=float(rk)); st=room_source.SlotState(stored_kwh=rel*sp.decay_hours if hasattr(sp,"decay_hours") else rel,release_kw=float(rel)); f=room_source.slot_forecast(sp,st,12,.25)
            if rel>rk: tot+=1; bad+=float(max(f))>rk+1e-6
    print(f"RESULT s1_72_rated_ignored_cells={bad} of {tot} (release above rated)")
    K=[(0.,False,.2),(2.,False,.2),(2.,True,.2),(0.,False,.05),(2.,False,.05),(2.,True,.05)]
    for k,r in zip(K,ex.map(rated,K)): print("rated,capped,coeff",k,r); print(f"RESULT s1_72_plan_kwh_rated{k[0]:.0f}_cap{int(k[1])}_coeff{k[2]}={r[0]}")
def cop(a):
    sig,heat,sees=a; cfg={**DH,C.CONF_POWER_ENTITY:"sensor.pw",C.CONF_THERMAL_POWER_ENTITY:"sensor.th",C.CONF_HEAT_METER_SEES_DHW:sees}; st={"sensor.pw":(3.0,"power"),"sensor.th":(heat,"power"),"sensor.dhw":44.0}
    if sig=="mode": cfg[C.CONF_HEAT_PUMP_MODE_ENTITY]="select.mode"; st["select.mode"]=FakeState("Hot water",attributes={"options":["Heating","Hot water","Heating + hot water","Off"]})
    if sig=="duty": cfg[C.CONF_HEAT_PUMP_DUTY_ENTITY]="sensor.duty"; st["sensor.duty"]=("dhw","plain")
    if sig=="both": cfg.update({C.CONF_HEAT_PUMP_MODE_ENTITY:"select.mode",C.CONF_HEAT_PUMP_DUTY_ENTITY:"sensor.duty"}); st.update({"select.mode":FakeState("Heating + hot water",attributes={"options":["Heating","Hot water","Heating + hot water","Off"]}),"sensor.duty":("dhw","plain")})
    H=House(cfg,st).boot(T0); m=H.c._learned.measured_cop; n=0; real=type(m).record
    from heatpump_optimizer import flow_meter; runs=[]; rr=flow_meter.read_heat_output_kw
    def rec(self,*x,**k): nonlocal n; n+=1; return real(self,*x,**k)
    def rd(reader,cf,temps=None,run=None): runs.append(run); return rr(reader,cf,temps,run)
    with mock.patch.object(type(m),"record",rec), mock.patch.object(flow_meter,"read_heat_output_kw",rd):
        for i in range(6): H.cycle(step(i))
    L=H.c._learned; return n,L.measured_cop.cop,L.cop_samples,round(L.cop_scale,3),L.measured_cop.refusal,runs[-1] if runs else None,H.c._pump_signals.mode_observed
def g_cop(ex):
    K=[(s,h,x) for s in ("none","duty","mode","both") for h,x in ((9.0,False),(1.5,False),(0.0,False),(9.0,True))]
    for k,r in zip(K,ex.map(cop,K)): print("signal,meter kW,sees",k,"recorded,cop,samples,scale,refusal,run,mode_observed",r); print(f"RESULT s1_73_recorded_{k[0]}_meter{k[1]}_sees{int(k[2])}={r[0]} count, scale {r[3]}")
def loop(a):
    sens,fix,up,pmax,lag,out=a; cfg={"heat_pump_max_power":pmax,"heat_pump_min_power":min(.5,pmax/3),"two_zone_mode":"on","lower_floor_emitter":"radiators","upper_floor_emitter":up,"building_preset_enabled":True,"heated_area_m2":140.0,"building_structure":"timber_slab","building_era":"1980_2005"}; ret=33.0; room=21.0
    if sens: cfg["floor_return_temp_entity"]="sensor.ret"
    H=House(cfg,{"sensor.ret":ret},out=out).boot(T0); UA,CC,heat=.13,7.0,0.0; lo=99; tr=[]; off=0
    from heatpump_optimizer import emitters,thermal_model as tm; real=emitters.read_fields
    def f(p): return () if fix else real(p)
    with mock.patch.object(tm,"read_fields",f):
        for i in range(0,48):
            H.st["sensor.ret"]=round(ret,1); H.st["sensor.indoor"]=round(room,2); d=H.cycle(step(i)); q=3.0*float(H.c._current_action.get("power") or 0) if H.c._current_action.get("heat_pump_on",True) else 0.0
            ret+=lag*(room+3.5*min(q,5.)-ret); room+=(q-UA*(room-out))*.5/CC; heat+=q*.5; lo=min(lo,room); off+=q<.05; tr.append((round(ret),round(room,1),round(q,1)))
    return round(heat,1),round(lo,2),round(room,2),off,tr[::4]
LV=((.8,-3.),(.2,-3.),(.2,-10.))
def g_loop(ex):
    K=[(x,f,"floor",1.5,l,o) for l,o in LV for x,f in ((False,False),(True,False),(True,True))]
    for k,r in zip(K,ex.map(loop,K)): print("sensor,fix,upper,max kW,lag,out",k,r); print(f"RESULT s2_01_closed_loop_lag{k[4]}_out{k[5]:.0f}_sensor{int(k[0])}_fix{int(k[1])}=heat {r[0]} kWh/24h, lowest room {r[1]} C, end {r[2]} C, idle {r[3]} of 48")
if __name__=="__main__":
    with ProcessPoolExecutor(int(V.os.environ.get("VW","2"))) as ex:
        for g in sys.argv[1:]:
            try: globals()["g_"+g](ex)
            except Exception: traceback.print_exc(file=sys.stdout)
    V.footer()
