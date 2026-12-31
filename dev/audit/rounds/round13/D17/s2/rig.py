"""Shared rig of seat D17-s2 (round 13): the real config/options flow -> entry -> coordinator -> solved cycles.

Not a harness by itself: cells.py, sysid_arm.py, learn_pause.py, flow_cells.py import it.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Run from the export root, PYTHONPATH=tests/hastub.
`python3 rig.py dump` prints every shown setup schema (key, default, options).
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v,"1")
import sys,asyncio,time,resource,logging,math
sys.path[:0]=["tests","custom_components"]
from datetime import datetime,timedelta,timezone
logging.disable(logging.CRITICAL)
from harness import FakeHass,FakeEntry,FakeState
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage
from homeassistant.data_entry_flow import AbortFlow
from heatpump_optimizer import const,config_flow as CF,coordinator as C
UTC=timezone.utc
dt_util.DEFAULT_TIME_ZONE=UTC
THU=datetime(2026,1,15,0,0,tzinfo=UTC); SAT=datetime(2026,1,17,0,0,tzinfo=UTC)
_T0=(time.process_time(),time.thread_time())
LOOP=asyncio.new_event_loop(); asyncio.set_event_loop(LOOP)
def run(c): return LOOP.run_until_complete(c)
async def _settle(t=2.0):
    for _ in range(20): await asyncio.sleep(0)
    left={x for x in asyncio.all_tasks() if x is not asyncio.current_task()}
    if left: await asyncio.wait(left,timeout=t)
def settle(): run(_settle())

def price_at(t,profile="peaky"):
    h=t.hour
    if profile=="flat": return 1.0
    return 0.5+(1.5 if h in (7,8,9,17,18,19) else 0.0)+0.02*h

class RunningHass(FakeHass):
    """FakeHass closes every spawned coroutine unrun (tests/harness.py), so no store load, save or restore happens;
    here a task runs on the rig's loop, as upstream's does."""
    def async_create_task(s,coro,name=None,eager_start=True): return LOOP.create_task(coro)
    def async_create_background_task(s,coro,name=None,eager_start=True): return LOOP.create_task(coro)
class House:
    """One Home Assistant: states, a weather entity answering get_forecasts, a price sensor."""
    def __init__(s,now=THU,indoor=21.0,outdoor=-3.0,wind=3.0,rain=0.0,profile="peaky",cond="cloudy",fc_out=None):
        s.hass=RunningHass(); s.now=now; s.profile=profile; s.outdoor=outdoor; s.wind=wind; s.rain=rain; s.cond=cond
        s.fc_out=outdoor if fc_out is None else fc_out; s.extra={}; s.indoor=indoor
        s.hass.services.async_register("weather","get_forecasts",s._forecast); s.tick(now)
        try: s.hass.config.latitude,s.hass.config.longitude=59.3,18.0
        except Exception: pass
    async def _forecast(s,call):
        d0=s.now.replace(minute=0,second=0,microsecond=0)
        return {"weather.home":{"forecast":[{"datetime":(d0+timedelta(hours=h)).isoformat(),"temperature":s.fc_out,
          "wind_speed":s.wind,"precipitation":s.rain,"condition":s.cond} for h in range(48)]}}
    def _raw(s,k):
        d=s.now.replace(hour=0,minute=0,second=0,microsecond=0)+timedelta(days=k)
        return [{"start":(d+timedelta(hours=h)).isoformat(),"end":(d+timedelta(hours=h+1)).isoformat(),"value":price_at(d+timedelta(hours=h),s.profile)} for h in range(24)]
    def set(s,eid,val,**attrs): s.extra[eid]=(val,attrs); s._put(eid,val,attrs)
    def hold(s,eid,val,since,**attrs):
        """A state that keeps its own age (a relay's), not re-stamped by tick()."""
        s.extra.pop(eid,None); s.hass.states.set(eid,FakeState(str(val),attributes=dict(attrs),last_updated=since))
    def _put(s,eid,val,attrs):
        s.hass.states.set(eid,FakeState(str(val),attributes=dict(attrs),unit=attrs.get("unit_of_measurement"),last_updated=s.now))
    def tick(s,now):
        s.now=now; dt_util.freeze(now)
        s._put("sensor.indoor",s.indoor,{"unit_of_measurement":"°C","device_class":"temperature"})
        s._put("sensor.outdoor",s.outdoor,{"unit_of_measurement":"°C","device_class":"temperature"})
        s._put("sensor.np",price_at(now,s.profile),{"raw_today":s._raw(0),"raw_tomorrow":s._raw(1),"unit_of_measurement":"SEK/kWh"})
        s._put("weather.home",s.cond,{"temperature":s.outdoor,"wind_speed":s.wind,"temperature_unit":"°C","wind_speed_unit":"m/s"})
        for e,(v,a) in s.extra.items(): s._put(e,v,a)

USER={"name":"House","price_source":"entity","weather_entity":"weather.home"}
PRICE={"price_entity":"sensor.np"}
SENS={"indoor":{"indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor"}}
CLEAR=object()  # a field the user emptied
class Refused(Exception): pass
def shown(r):
    return r.get("data_schema")
def prefilled(sch,answers):
    """What the frontend posts for an untouched field: its suggested value (computeInitialHaFormData)."""
    out={}
    for m,v in sch.schema.items():
        k=str(getattr(m,"schema",m)); inner=getattr(v,"schema",None)
        if hasattr(inner,"schema"):
            out[k]=prefilled(inner,answers.get(k,{})); continue
        sv=(getattr(m,"description",None) or {}).get("suggested_value")
        if sv is not None: out[k]=sv
    return {**out,**{k:v for k,v in answers.items() if not isinstance(out.get(k),dict) or not hasattr(getattr(dict((str(getattr(a,"schema",a)),b) for a,b in sch.schema.items())[k],"schema",None),"schema")}}
def submit(flow,step,form,answers):
    """Validate answers through the schema the page showed, as the frontend's submit is."""
    sch=shown(form); assert form["step_id"]==step,(form["step_id"],step)
    if sch is not None: answers={k:v for k,v in prefilled(sch,answers).items() if v!={} and v is not CLEAR}
    val=sch(answers) if sch is not None else answers
    try: r=run(getattr(flow,"async_step_"+step)(val))
    except AbortFlow as e: return {"type":"abort","reason":str(e)}
    if r.get("errors"): raise Refused((step,r["errors"]))
    return r
def nest(sens):
    """flat sensor answers -> the fresh page's sections"""
    out={}
    for k,v in sens.items():
        for sec,keys in SECT.items():
            if k in keys: out.setdefault(sec,{})[k]=v
    return out
SECT={"indoor":("indoor_temp_entity","outdoor_temp_entity"),"solar":("solar_forecast_source","solar_location","solar_radiation_entity"),
 "plant":("buffer_tank_temp_entity","dhw_temp_entity","floor_return_temp_entity","heat_pump_defrost_entity","heat_pump_fault_entity","heat_pump_mode_entity","heat_pump_online_entity","heat_pump_switch_entity","lower_floor_temp_entity")}
def setup(house,path="thermal",trace=None,**ans):
    """Walk the real wizard; ans maps step -> answers (user_sensors flat). Returns the created entry."""
    f=CF.HeatPumpOptimizerConfigFlow(); f.hass=house.hass; f.context={"source":"user"}
    T=trace if trace is not None else []
    def go(step,form,a):
        r=submit(f,step,form,a); T.append(step); return r
    r=run(f.async_step_user(None)); r=go("user",r,{**USER,**ans.get("user",{})})
    r=go("price_sensor",r,{**PRICE,**ans.get("price_sensor",{})})
    if r.get("step_id")=="scenario_savings": r=go("scenario_savings",r,ans.get("scenario_savings",{}))
    r=go("user_sensors",r,nest({"indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor",**ans.get("user_sensors",{})}))
    T.append(r.get("step_id"))
    if path=="now": r=run(f.async_step_finish_now())
    elif path=="quick":
        r=run(f.async_step_quick_setup(None))
        if r["step_id"]=="device_prefill": r=go("device_prefill",r,{})
        r=go("quick_setup",r,ans.get("quick_setup",{}))
        if r.get("step_id")=="quick_setup": r=go("quick_setup",r,ans.get("quick_setup",{}))
        r=run(f.async_step_finish_now())
    else:
        r=run(f.async_step_temperature(None)); r=go("temperature",r,ans.get("temperature",{})); T.append(r["step_id"])
        if path=="describe":
            r=run(f.async_step_building_describe(None)); r=go("building_describe",r,ans.get("building_describe",{})); r=go("building_extras",r,ans.get("building_extras",{}))
        else:
            r=run(f.async_step_thermal(None)); r=go("thermal",r,ans.get("thermal",{})); r=go("zones",r,ans.get("zones",{}))
        r=go("dhw",r,ans.get("dhw",{})); r=go("weather_sensitivity",r,ans.get("weather_sensitivity",{}))
    T.append(r["step_id"]); r=run(f.async_step_setup_overview({})); assert str(r["type"]).endswith("create_entry"),r
    e=FakeEntry(data=r["data"],options=r.get("options") or {}); e.title=r["title"]; e.unique_id=f.unique_id
    house.hass.config_entries.entries.append(e); return e
def options(house,entry,step,flat):
    """Submit one options page: flat answers put into the sections the page shows, the rest as shown."""
    f=CF.HeatPumpOptimizerOptionsFlow(entry); f.hass=house.hass
    form=run(getattr(f,"async_step_"+step)(None)); sch=shown(form); left=dict(flat); ans={}
    for m,v in sch.schema.items():
        k=str(getattr(m,"schema",m)); inner=getattr(v,"schema",None)
        if hasattr(inner,"schema"):
            sub={str(getattr(x,"schema",x)) for x in inner.schema}; ans[k]={q:left.pop(q) for q in list(left) if q in sub}
            ans[k]=prefilled(inner,ans[k])
        elif k in left: ans[k]=left.pop(k)
    assert not left,("not on page",step,left)
    r=run(getattr(f,"async_step_"+step)(sch({**prefilled(sch,{}),**ans})))
    if r.get("errors"): raise Refused((step,r["errors"]))
    if str(r["type"]).endswith("create_entry"): entry.options=dict(r["data"])
    return r
def coord(house,entry):
    """Built on a running loop, so the start-up store loads it spawns run (as in async_setup_entry)."""
    async def make():
        c=C.HeatPumpOptimizerCoordinator(house.hass,entry); await _settle(); return c
    c=run(make()); entry.runtime_data=c; return c
def cycle(house,c,now=None):
    if now is not None: house.tick(now)
    d=run(c._async_update_data()); c.data=d; settle(); return d
def fresh_disk(): storage._reset_store_disk()
def footer():
    p,t=time.process_time()-_T0[0],time.thread_time()-_T0[1]
    print(f"RESULT thread_factor={p/max(t,1e-9):.3f} ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap} count")
def dump():
    import voluptuous as vol
    def show(s,ind="  "):
        for m,v in s.schema.items():
            inner=getattr(v,"schema",None)
            if hasattr(inner,"schema"): print(ind+"["+str(m)+"]"); show(inner,ind+"    "); continue
            d=getattr(m,"default",None); d=d() if callable(d) and not isinstance(d,vol.Undefined) else None
            cfg=getattr(v,"config",v); o=cfg.get("options") if isinstance(cfg,dict) else None
            print(ind+str(m),type(m).__name__,"default=",d,(m.description or ""),(o if o else ({k:cfg[k] for k in("min","max","step") if k in cfg} if isinstance(cfg,dict) else cfg)))
    f=CF.HeatPumpOptimizerConfigFlow(); h=House(); f.hass=h.hass; f.context={}
    for st in ("user","scenario_savings","user_sensors","device_prefill","temperature","building_describe","building_extras","thermal","zones","dhw","weather_sensitivity","quick_setup","zone_groups","zone_group","assistant_setup","assistant_setup_ai_task"):
        try:
            if st=="quick_setup": f._quick_path=True
            r=run(getattr(f,"async_step_"+st)(None)); print("##",st,"->",r.get("step_id"),r.get("type")); show(r["data_schema"])
        except Exception as e: print("##",st,"ERR",repr(e)[:300])
if __name__=="__main__":
    if sys.argv[1:]==["dump"]: dump(); sys.exit()
    h=House(); e=setup(h,dhw={"dhw_enabled":True}); print(e.data,e.options); c=coord(h,e); d=cycle(h,c); d2=cycle(h,c,THU+timedelta(minutes=30))
    print("wx",len(c._weather_forecast),d["optimization_status"],d["predicted_cost"])
    for k in ("space_plan","dhw_plan","horizon","battery","predictive_info","insight"): print(k,{a:(repr(b)[:110]) for a,b in d[k].items()})
    footer()
