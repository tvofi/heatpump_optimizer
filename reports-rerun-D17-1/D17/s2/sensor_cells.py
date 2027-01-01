"""D17-s2 entity-role setup fields, on the FRESH page (sectioned) and on RECONFIGURE (flat, the enumerator's '#2').

Metric: per role and page, the documented observable with the entity assigned against the same house without it (or with the
other reading), after a restart too. Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/sensor_cells.py
Expected: RESULT checks_failing as in REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4 vCPU.
Perturbation: --drop pops the assigned key from the created entry; every role check must then fail.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
from multiprocessing import Pool
import traceback
DROP="--drop" in sys.argv
TC=dict(unit_of_measurement="°C",device_class="temperature")
class Resp:
    def __init__(s,p): s.p=p; s.status=200
    async def json(s,**k): return s.p
    async def __aenter__(s): return s
    async def __aexit__(s,*a): return False
class Meteo:
    calls=[]
    def get(s,url,params=None,**k):
        s.calls.append((url,dict(params or {}))); t=[THU+timedelta(hours=x) for x in range(-24,72)]
        return Resp({"hourly":{"time":[x.strftime("%Y-%m-%dT%H:%M") for x in t],"shortwave_radiation":[400.0 if 9<=x.hour<=15 else 0.0 for x in t]}})
def build(page,sens,states=(),house=None,**ans):
    """The role assigned on the fresh page, or added later through Reconfigure."""
    fresh_disk(); h=House(**(house or {}))
    for e,v,a in states: h.set(e,v,**a)
    if page=="fresh": e=setup(h,user_sensors=sens,**ans)
    else:
        e=setup(h,**ans); f=CF.HeatPumpOptimizerConfigFlow(); f.hass=h.hass; f.context={"source":"reconfigure","entry_id":e.entry_id}
        r=run(f.async_step_reconfigure(None)); r=submit(f,"user",r,{}); r=submit(f,"price_sensor",r,{}); r=submit(f,"user_sensors",r,sens)
        assert r.get("reason")=="reconfigure_successful",r
    if DROP:
        for k in sens: e.data.pop(k,None); e.options.pop(k,None)
    return h,e
DH={"dhw":{"dhw_enabled":True}}
def first(page,sens,states=(),at=THU,**k):
    h,e=build(page,sens,states,**k); h.tick(at); c=coord(h,e); d=cycle(h,c); h.tick(at+timedelta(minutes=2)); d2=cycle(h,coord(h,e)); return h,e,c,d,d2
def E(d): return d["space_plan"]["total_energy_kwh"]
def simple(key,ent,key_payload,a,b,extra=None,attrs=TC,**k):
    def f(page):
        v=[]
        for x in (a,b):
            h,e,c,d,d2=first(page,{key:ent},[(ent,x,attrs)],**k); v.append((d[key_payload],d2[key_payload]))
        return v==[(float(a),float(a)),(float(b),float(b))],v
    return f
def indoor(page):
    v=[]
    for x in (19.0,23.0):
        fresh_disk(); h,e,c,d,d2=first(page,{"indoor_temp_entity":"sensor.room"},[("sensor.room",x,TC)]); v.append((d["indoor_temperature"],E(d),E(d2)))
    return v[0][0]==19 and v[1][0]==23 and v[0][1]>v[1][1] and v[0][2]>v[1][2],v
def outdoor(page):
    v=[]
    for x in (-8.0,6.0):
        h,e,c,d,d2=first(page,{"outdoor_temp_entity":"sensor.out2"},[("sensor.out2",x,TC)]); v.append((d["outdoor_temperature"],d2["outdoor_temperature"],E(d),d["horizon"]["outdoor"][0]))
    return v[0][0]==-8 and v[1][0]==6 and v[0][1]==-8,v
def switch(page):
    h,e=build(page,{"heat_pump_switch_entity":"switch.hp"},house=dict(indoor=21.0,outdoor=6.0,fc_out=6.0)); h.hold("switch.hp","on",THU-timedelta(hours=5)); log=[]; plan=[]
    async def sw(call):
        log.append((h.now.strftime("%H:%M"),call.service)); h.hold("switch.hp","on" if call.service=="turn_on" else "off",h.now)
    for dom in ("switch","homeassistant"):
        for s in ("turn_on","turn_off"): h.hass.services.async_register(dom,s,sw)
    c=coord(h,e)
    for k in range(20):
        d=cycle(h,c,THU+timedelta(minutes=30*k)); plan.append((d["current_action"]["heat_pump_on"],h.hass.states.get("switch.hp").state=="on"))
        if k>=16 and not plan[-1][1]: break   # leave the pump off, inside the 7-10 price peak
    was=h.hass.states.get("switch.hp").state
    import heatpump_optimizer as HP
    from heatpump_optimizer import off_restore
    try: run(HP.async_unload_entry(h.hass,e)); how="unload"
    except Exception as x: how=repr(x)[:200]
    settle(); after=h.hass.states.get("switch.hp").state
    peak=all(not on for on,_ in plan[15:]); agree=sum(x==y for x,y in plan)
    return any(x[1]=="turn_off" for x in log) and peak and was=="off" and after=="on",(log,f"plan/switch agree {agree}/{len(plan)}",was,after,how)
def meteo(page,loc=None):
    from heatpump_optimizer import open_meteo as OM
    v={}
    for src in ("weather","open_meteo"):
        Meteo.calls=[]; m=Meteo(); OM.async_get_clientsession=lambda h,*a,**k:m
        import heatpump_optimizer.coordinator as cc
        s={"solar_forecast_source":src}
        if loc: s["solar_location"]=loc
        h,e,c,d,d2=first(page,s); v[src]=(max(d["solar_forecast"] or [0]) if not isinstance((d["solar_forecast"] or [0])[0],dict) else max(x.get("radiation",x.get("value",0)) or 0 for x in d["solar_forecast"]),max(d["horizon"]["solar_gain"]),max(d2["horizon"]["solar_gain"]),sorted({(x[1].get("latitude"),x[1].get("longitude")) for x in Meteo.calls}))
    return v
def source(page):
    v=meteo(page); return v["weather"][1]==0 and v["weather"][3]==[] and v["open_meteo"][1]>0 and v["open_meteo"][2]>0,v
def location(page):
    v=meteo(page,{"latitude":40.0,"longitude":-3.0}); q=v["open_meteo"][3]; return bool(q) and all(abs(float(a)-40)<.01 and abs(float(b)+3)<.01 for a,b in q) and v["weather"][3]==[],v
def radiation(page):
    v=[]
    for x in (0,600):
        h,e,c,d,d2=first(page,{"solar_radiation_entity":"sensor.sun"},[("sensor.sun",x,dict(unit_of_measurement="W/m²",device_class="irradiance"))]); v.append((d["solar_radiation"],d["solar_heat_gain"],d2["solar_heat_gain"]))
    return v[0][1]==0 and v[1][0]==600 and v[1][1]>0 and v[1][2]>0,v
def floor(page):
    v=[]
    for x in (21.0,28.0,40.0):
        h,e,c,d,d2=first(page,{"floor_return_temp_entity":"sensor.fr"},[("sensor.fr",x,TC)]); v.append((d["floor_return_temperature"],d["slab_temperature"],round(E(d),2),d["battery"]["stored_energy_kwh"]))
    return v[1][1]>v[0][1] and v[1][2]<v[0][2] and v[2][1]<=v[1][1],v
def lower(page):
    v=[]
    for x in (18.0,22.0):
        h,e,c,d,d2=first(page,{"lower_floor_temp_entity":"sensor.lf"},[("sensor.lf",x,TC)],zones={"two_zone":True}); v.append((d["lower_floor_temperature"],d["horizon"]["lower"][0],E(d),d2["lower_floor_temperature"]))
    return v[0][0]==18 and v[1][0]==22 and v[0][2]>v[1][2] and v[0][3]==18,v
def dhw(page):
    v=[]
    for x in (30.0,54.0):
        h,e,c,d,d2=first(page,{"dhw_temp_entity":"sensor.tank"},[("sensor.tank",x,TC)],**DH); v.append((d["dhw_temperature"],d["dhw_plan"]["total_energy_kwh"],d2["dhw_temperature"]))
    return v[0][0]==30 and v[0][1]>v[1][1] and v[0][2]==30,v
def buffer(page):
    h,e=build(page,{"buffer_tank_temp_entity":"sensor.buf"},[("sensor.buf",60.0,TC)],house=dict(outdoor=22.0,fc_out=22.0,indoor=24.0),thermal={"buffer_tank_volume":500}); c=coord(h,e); t=60.0
    for k in range(30):
        h.set("sensor.buf",round(t,2),**TC); d=cycle(h,c,THU+timedelta(minutes=30*k)); t-=(t-20)*.012*.5
    d2=cycle(h,coord(h,e)); return d["buffer_tank_temperature"]>21 and d["buffer_cooling_samples"]>0 and d2["buffer_cooling_samples"]==d["buffer_cooling_samples"],(d["buffer_tank_temperature"],d["buffer_cooling_samples"],d["buffer_cooling_rate"],d2["buffer_cooling_samples"])
def mode(page):
    v={}
    for m in ("cooling","heating","hot water","heating + hot water"):
        h,e,c,d,d2=first(page,{"heat_pump_mode_entity":"select.mode"},[("select.mode",m,{"options":["cooling","heating","hot water","heating + hot water"]})],**DH); s=d["heat_pump_signals"]
        v[m]=(s["space_heat_available"],s["dhw_available"],round(E(d),2),d["dhw_plan"]["total_energy_kwh"],round(E(d2),2))
    return v["cooling"][2]==0 and v["cooling"][4]==0 and v["hot water"][2]==0 and v["heating"][3]==0 and v["heating"][2]>0 and v["heating + hot water"][2]>0 and v["heating + hot water"][3]>0,v
def flag(key,bad,good,test):
    def f(page):
        v=[]
        for x in (good,bad):
            h,e=build(page,{key:"binary_sensor.f"},[("binary_sensor.f",x,{})]); c=coord(h,e)
            for k in range(4): d=cycle(h,c,THU+timedelta(minutes=30*k))
            d2=cycle(h,coord(h,e)); v.append((d["learners_frozen"],d["learner_freeze_reason"],d2["learners_frozen"],d["input_health"],d["current_action"].get("mode"),{k:s for k,s in d["heat_pump_signals"].items() if k in("defrosting","online","fault","fault_active")}))
        return test(v),v
    return f
R={"indoor_temp_entity":indoor,"outdoor_temp_entity":outdoor,"heat_pump_switch_entity":switch,"solar_radiation_entity":radiation,"solar_forecast_source":source,"solar_location":location,
"floor_return_temp_entity":floor,"lower_floor_temp_entity":lower,"dhw_temp_entity":dhw,"buffer_tank_temp_entity":buffer,"heat_pump_mode_entity":mode,
"heat_pump_defrost_entity":flag("heat_pump_defrost_entity","on","off",lambda v:not v[0][0] and v[1][0] and v[1][2]),
"heat_pump_online_entity":flag("heat_pump_online_entity","off","on",lambda v:not v[0][0] and v[1][0] and v[1][2]),
"heat_pump_fault_entity":flag("heat_pump_fault_entity","on","off",lambda v:not v[0][0] and v[1][0] and v[1][2])}
def one(a):
    k,p=a
    try: ok,v=R[k](p); return k,p,bool(ok),str(v)
    except Exception: return k,p,False,traceback.format_exc()[-700:]
if __name__=="__main__":
    want=[a for a in sys.argv[1:] if not a.startswith("--")]
    with Pool(4) as p: O=p.map(one,[(k,g) for k in R if not want or k in want for g in ("fresh","reconfigure")],chunksize=1)
    for k,g,ok,v in O: print("CHECK",k,g,ok,v)
    print("RESULT checks=%d count"%len(O)); print("RESULT checks_failing=%d count"%sum(not o[2] for o in O)); footer()
