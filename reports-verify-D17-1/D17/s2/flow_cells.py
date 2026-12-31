"""D17-s2 flow-only fields and the 22 setup steps: prices, scenario, quick setup, device pre-fill, assistant, zones, reauth, name.

Metric: per field, its documented observable in the created entry AND the solved payload (or, for a page's own promise, the
next page), field set against field unset. Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/flow_cells.py
Expected: RESULT checks_failing as in REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4 vCPU.
Perturbation: --noderive replaces quick_setup.derive by the identity; the quick_setup.* rows must then fail.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
from multiprocessing import Pool
import traceback,json
from heatpump_optimizer import quick_setup as QS
if "--noderive" in sys.argv: QS.derive=lambda a,d:{}
TC=dict(unit_of_measurement="°C",device_class="temperature")
def E(d): return d["space_plan"]["total_energy_kwh"]
def conf(e): return {**e.data,**e.options}
def flow(h,ctx=None):
    f=CF.HeatPumpOptimizerConfigFlow(); f.hass=h.hass; f.context=ctx or {"source":"user"}; return f
def new(**k): fresh_disk(); return House(**k)
def solved(h,e): return cycle(h,coord(h,e))
class TR:
    def __init__(s,p,st=200): s.p=p; s.status=st
    async def json(s,**k): return s.p
    async def text(s): return json.dumps(s.p)
    def raise_for_status(s): pass
    async def __aenter__(s): return s
    async def __aexit__(s,*a): return False
class Tibber:
    """answers the token probe and the price query; records the tokens it was sent"""
    ok={"good","good2"}; seen=[]
    def post(s,url,json=None,headers=None,**k):
        tok=(headers or {}).get("Authorization","").replace("Bearer ",""); Tibber.seen.append(tok)
        if tok not in s.ok: return TR({"errors":[{"message":"unauth"}]},401)
        day=lambda k:[{"total":3.0+0.01*i,"startsAt":(THU+timedelta(days=k,hours=i)).isoformat(),"level":"NORMAL"} for i in range(24)]
        pi={"current":{"total":3.0,"startsAt":THU.isoformat(),"level":"NORMAL","currency":"SEK"},"today":day(0),"tomorrow":day(1)}
        return TR({"data":{"viewer":{"name":"H","homes":[{"id":"1","currentSubscription":{"priceInfo":pi}}]}}})
def tibber_on():
    from heatpump_optimizer import price_model as PM
    Tibber.seen=[]; t=Tibber()
    for m in (CF,PM,C):
        if hasattr(m,"async_get_clientsession"): m.async_get_clientsession=lambda *a,**k:t
def tib_entry(h,extra={}):
    f=flow(h); r=run(f.async_step_user(None)); r=submit(f,"user",r,{**USER,"price_source":"tibber"}); assert r["step_id"]=="price_tibber",r
    r=submit(f,"price_tibber",r,{"tibber_token":"good"}); r=submit(f,"user_sensors",r,nest({"indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor"}))
    r=run(f.async_step_finish_now()); r=run(f.async_step_setup_overview({})); e=FakeEntry(data={**r["data"],**extra},options=r["options"]); e.unique_id=f.unique_id; h.hass.config_entries.entries.append(e); return e
def reconf(h,e,page,ans,user={}):
    f=flow(h,{"source":"reconfigure","entry_id":e.entry_id}); r=run(f.async_step_reconfigure(None)); r=submit(f,"user",r,user); keys=[str(getattr(m,"schema",m)) for m in r["data_schema"].schema]
    r=submit(f,page,r,ans); r=submit(f,"user_sensors",r,{}); assert r["reason"]=="reconfigure_successful",r; return keys
T={}
def t(*names):
    def d(f): T[names]=f; return f
    return d
@t("user.name","step user")
def _():
    h=new(); a=setup(h,"now",user={"name":"Cabin"}); return a.title=="Cabin" and conf(a).get("name")=="Cabin",a.title
@t("user.weather_entity")
def _():
    v=[]
    for w in ("weather.home","weather.b"):
        h=new(); 
        async def fc(call):
            ids=call.data.get("entity_id"); ids=[ids] if isinstance(ids,str) else ids; r=await h._forecast(call); out={}
            for i in ids:
                x=[dict(q,temperature=-12.0 if i=="weather.b" else 4.0) for q in r["weather.home"]["forecast"]]; out[i]={"forecast":x}
            return out
        h.hass.services.async_register("weather","get_forecasts",fc); h.set("weather.b","cloudy",temperature=-12,wind_speed=1); d=solved(h,setup(h,user={"weather_entity":w})); v.append((d["horizon"]["outdoor"][95],E(d)))
    return v[0][1]<v[1][1] and abs(v[0][0]-4)<.5 and abs(v[1][0]+12)<.5,v
@t("user.price_source","price_sensor.price_entity","price_tibber.tibber_token","step price_sensor","step price_tibber")
def _():
    tibber_on(); h=new(); d1=solved(h,setup(h)); s1=list(Tibber.seen); h=new(); d2=solved(h,tib_entry(h)); return d1["current_price"]==0.5 and s1==[] and d2["current_price"]==3.0 and set(Tibber.seen)=={"good"},(d1["current_price"],s1,d2["current_price"],set(Tibber.seen))
@t("price_tibber.price_entity")
def _():
    tibber_on(); v=[]
    for a in ({},{"price_entity":CLEAR}):
        h=new(); e=tib_entry(h,{"price_entity":"sensor.np"}); k=reconf(h,e,"price_tibber",a); d=solved(h,e); v.append((k,conf(e).get("price_entity"),d["current_price"]))
    return v[0][1:]==("sensor.np",3.0) and v[1][1:]==(None,3.0),v
@t("price_sensor.tibber_token")
def _():
    tibber_on(); v=[]
    for a in ({},{"tibber_token":CLEAR}):
        h=new(); e=setup(h); e.data["tibber_token"]="good2"; k=reconf(h,e,"price_sensor",a); Tibber.seen=[]; d=solved(h,e); v.append((k,conf(e).get("tibber_token"),d["current_price"],list(Tibber.seen)))
    return v[0][1:]==("good2",0.5,[]) and v[1][1:]==(None,0.5,[]),v
@t("reauth_confirm.tibber_token","step reauth_confirm")
def _():
    tibber_on(); h=new(); e=tib_entry(h); e.data["tibber_token"]="stale"; f=flow(h,{"source":"reauth","entry_id":e.entry_id}); r=run(f.async_step_reauth(dict(e.data)))
    try: submit(f,"reauth_confirm",r,{"tibber_token":"bad"}); bad="accepted"
    except Refused as x: bad=str(x)
    r=submit(f,"reauth_confirm",r,{"tibber_token":"good2"}); Tibber.seen=[]; d=solved(h,e); d2=solved(h,e)
    return bad!="accepted" and r["reason"]=="reauth_successful" and conf(e)["tibber_token"]=="good2" and d["current_price"]==3 and set(Tibber.seen)=={"good2"},(bad,r["reason"],set(Tibber.seen))
@t("user.scenario_savings_enabled","step scenario_savings","step user_sensors")
def _():
    a,b=[],[]; h=new(); setup(h,"now",trace=a); h=new(); setup(h,"now",trace=b,user={"scenario_savings_enabled":True}); return "scenario_savings" not in a and "scenario_savings" in b,(a,b)
def scen(at=THU,**k):
    from heatpump_optimizer import scenario_offer as SO
    from heatpump_optimizer.entry_config import EntryConfig
    M0=datetime(2026,1,31,18,0,tzinfo=UTC); h=new(now=M0); h.set("sensor.alt",4.0,raw_today=[dict(x,value=4.0) for k in (0,1) for x in h._raw(k)],raw_tomorrow=[dict(x,value=4.0) for x in h._raw(1)],unit_of_measurement="SEK/kWh")
    e=setup(h,"now",user={"scenario_savings_enabled":True},scenario_savings=k); h.set("sensor.p",0,unit_of_measurement="kW",device_class="power"); options(h,e,"entities_metering",{"heat_pump_power_entity":"sensor.p"}); c=coord(h,e)
    for i in range(14):
        d=cycle(h,c,M0+timedelta(minutes=30*i)); h.set("sensor.p",round(d["current_action"]["power"],3),unit_of_measurement="kW",device_class="power"); h.indoor=round(d["horizon"]["room"][1],2)
    p=SO.pending_scenario_field(h.hass,EntryConfig.from_mapping(conf(e)),d["current_price"],h.now,owner=e); c2=coord(h,e); d2=cycle(h,c2)
    rows=[{a:b for a,b in r.items() if "scen" in a} for r in d["savings_months"]]
    rows2=[{a:b for a,b in r.items() if "scen" in a} for r in d2["savings_months"]]
    return d.get("scenario_savings"),p.get("scenario_price"),rows,d["current_price"],rows2
@t("scenario_savings.scenario_savings_enabled")
def _():
    a=scen(scenario_savings_enabled=True,scenario_flat_price=1.0); b=scen(scenario_savings_enabled=False); return a[0] is not None and b[0] is None and b[1] is None,(a,b)
@t("scenario_savings.scenario_flat_price")
def _():
    a=scen(scenario_savings_enabled=True,scenario_flat_price=.5); b=scen(scenario_savings_enabled=True,scenario_flat_price=5.); return (a[1],b[1])==(.5,5.) and abs(b[2][0]['scenario_baseline_sek']/a[2][0]['scenario_baseline_sek']-10)<.05 and a[2]==a[4],(a,b)
@t("scenario_savings.scenario_template","scenario_savings.scenario_scale","scenario_savings.scenario_offset")
def _():
    a=scen(scenario_savings_enabled=True,scenario_template="scaled",scenario_scale=2.,scenario_offset=.25); b=scen(scenario_savings_enabled=True,scenario_template="scaled",scenario_scale=3.,scenario_offset=-.1)
    return abs(a[1]-(2*a[3]+.25))<1e-9 and abs(b[1]-(3*b[3]-.1))<1e-9 and a[2]!=b[2],(a,b)
@t("scenario_savings.scenario_entity","scenario_savings.scenario_currency_factor")
def _():
    a=scen(scenario_savings_enabled=True,scenario_template="price_entity",scenario_entity="sensor.alt",scenario_currency_factor=1.); b=scen(scenario_savings_enabled=True,scenario_template="price_entity",scenario_entity="sensor.alt",scenario_currency_factor=2.5)
    return a[1]==4 and b[1]==10 and abs(b[2][0]['scenario_baseline_sek']/a[2][0]['scenario_baseline_sek']-2.5)<.01,(a,b)
@t("scenario_savings.scenario_source")
def _():
    a=scen(scenario_savings_enabled=True,scenario_source="external_integration",scenario_entity="sensor.alt",scenario_flat_price=1.); return a[1]==4 and a[0]["source"]=="external_integration",a
@t("temperature.target_temperature","step temperature")
def _():
    from heatpump_optimizer import climate as CL
    v=[]
    for x in (20.0,22.0):
        h=new(); e=setup(h,temperature={"target_temperature":x}); c=coord(h,e); cycle(h,c); ent=CL.HeatPumpOptimizerClimate(c,e); ent.hass=h.hass; c2=coord(h,e); cycle(h,c2); v.append((ent.target_temperature,CL.HeatPumpOptimizerClimate(c2,e).target_temperature))
    h=new()
    try: setup(h,temperature={"target_temperature":18,"min_temperature":19}); out="accepted"
    except Refused as x: out=str(x)
    return v==[(20.0,20.0),(22.0,22.0)] and out!="accepted",(v,out)
def quick(sens={},states=(),**q):
    h=new(); [h.set(a,b,**k) for a,b,k in states]; e=setup(h,"quick",user_sensors=sens,quick_setup=q); return h,e
def pair(key,a,b,m,ok,extra={}):
    v=[]
    for x in (a,b):
        h,e=quick(**{**extra,key:x}); c=coord(h,e); d=cycle(h,c); v.append((m(d,conf(e)),m(cycle(h,coord(h,e)),conf(e))))
    return ok(v[0][0],v[1][0]) and ok(v[0][1],v[1][1]),v
up=lambda a,b:b>a+1e-9
slab=lambda d,c:sum(x["usable_capacity_kwh"] for x in d["battery"]["components"] if x["name"]=="slab")
en=lambda d,c:E(d)
drop=lambda d,c:d["horizon"]["room"][0]-d["horizon"]["room"][7]
for n,a in {"two_zone":(False,True,lambda d,c:float(d["two_zone_enabled"]),up),"buffer_tank":(False,True,lambda d,c:c.get("buffer_tank_volume",35),lambda a,b:a!=500 and b==500),
 "dhw_tank":(False,True,lambda d,c:sum(x or 0 for x in d["horizon"].get("dhw_power") or []),up),"building_structure":("timber_crawlspace","masonry",drop,lambda a,b:b<a),
 "building_era":("low_energy","pre_1960",en,up),"building_foundation":("none","crawlspace",en,up),"heated_area_m2":(80,160,en,up),"lower_floor_emitter":("radiators","floor",slab,up)}.items():
    T[("quick_setup."+n,)]=(lambda n=n,a=a:pair(n,*a))
@t("quick_setup.upper_floor_emitter")
def _():
    m=lambda d,c:c.get("upper_floor_thermal_mass"),; one=pair("upper_floor_emitter","radiators","floor",en,lambda a,b:abs(a-b)<.2); two=pair("upper_floor_emitter","radiators","floor",lambda d,c:max(d["horizon"]["upper"])-min(d["horizon"]["upper"]),lambda a,b:abs(a-b)>1e-3,{"two_zone":True}); return one[0] and two[0],(one[1],two[1])
@t("quick_setup.wood_furnace","quick_setup.wood_buffer_tank","quick_setup.wood_tank_top_entity","quick_setup.wood_tank_bottom_entity","step quick_setup")
def _():
    st=[("sensor.top",80,TC),("sensor.bot",60,TC),("sensor.buf",40,TC)]; v={}
    for n,q in {"none":{},"top":{"wood_tank_top_entity":"sensor.top"},"bottom":{"wood_tank_bottom_entity":"sensor.bot"},"both":{"wood_tank_top_entity":"sensor.top","wood_tank_bottom_entity":"sensor.bot"}}.items():
        h,e=quick({"buffer_tank_temp_entity":"sensor.buf"},st,wood_furnace=True,wood_buffer_tank=True,**q); d=solved(h,e); v[n]={"kwh":d["external_heat"].get("wood_energy_kwh")}; v[n]["cfg"]={k:x for k,x in conf(e).items() if "wood" in k}
    h,e=quick(); v["off"]={k:x for k,x in conf(e).items() if "wood" in k}
    w=lambda k:round(max(0,k)*500*4.186/3600,1)
    return v["both"]["cfg"].get("wood_furnace_enabled") is True and not v["off"].get("wood_furnace_enabled") and v["bottom"]["kwh"] is None and v["none"]["kwh"] is None and abs(v["both"]["kwh"]-w(70-42))<.15 and abs(v["top"]["kwh"]-w(75-42))<.15,v
SLUG=None
def device(h):
    sys.path.insert(0,"tools/devices"); import gen_device_fixtures as g
    from homeassistant.helpers import device_registry as dr,entity_registry as er
    fx=g.load("tuya_heat_pump_000004k4z6.json"); dr.async_get(h.hass).add("dev",name=fx["device_name"]); reg=er.async_get(h.hass)
    for r in fx["records"]: reg.add(r["entity_id"],unique_id=r["unique_id"],device_id="dev",platform="tuya_heat_pump",original_name=r["original_name"],original_device_class=r["device_class"],unit_of_measurement=r["unit"])
    val={}
    for r in fx["records"]:
        eid=r["entity_id"]; dom=eid.split(".")[0]; u=r["unit"]; val[eid]={"sensor":"37.5","number":"50","switch":"off","binary_sensor":"off","select":"heating"}.get(dom,"on")
        h.set(eid,val[eid],**({"unit_of_measurement":u} if u else {}),**({"device_class":r["device_class"]} if r["device_class"] else {}))
    # roles the fixture lacks are matched by name: the entities the help names
    for dom,name,v,u,dc in (("number","DHW economic temperature","43","°C",None),("number","Anti-legionella setpoint","63","°C",None),("sensor","Rated capacity","12","kW",None),("sensor","Compressor actual frequency","45","Hz","frequency"),("sensor","Fault description","E1",None,None),("binary_sensor","Fault alarm","off",None,"problem")):
        eid=dom+".hp_"+name.lower().replace(" ","_").replace("-","_"); reg.add(eid,unique_id=eid,device_id="dev",platform="tuya_heat_pump",original_name=name,original_device_class=dc,unit_of_measurement=u); h.set(eid,v,**({"unit_of_measurement":u} if u else {}),**({"device_class":dc} if dc else {}))
@t("device_prefill.*","step device_prefill")
def _():
    h=new(); device(h); f=flow(h); r=run(f.async_step_user(None)); r=submit(f,"user",r,USER); r=submit(f,"price_sensor",r,PRICE); r=submit(f,"user_sensors",r,nest({"indoor_temp_entity":"sensor.indoor"}))
    r=run(f.async_step_quick_setup(None)); r=submit(f,"device_prefill",r,{"prefill_device":"dev"}); sch=r["data_schema"]; got=prefilled(sch,{}); 
    for m in sch.schema:
        dd=getattr(m,"default",None)
        if callable(dd):
            try: got.setdefault(str(m),dd())
            except Exception: pass
    before=dict(f._data); r2=submit(f,"device_prefill",r,{}); r2=submit(f,"quick_setup",r2,{"dhw_tank":True}); 
    if r2.get("step_id")=="device_prefill": r2=submit(f,"device_prefill",r2,{})
    r2=run(f.async_step_finish_now()); r2=run(f.async_step_setup_overview({})); cfg={**r2["data"],**r2["options"]}; want=[l.split(".",1)[1].strip() for l in os.popen(sys.executable+" tools/audit/enumerate.py d17-features --kind config-field") if "device_prefill." in l]
    e=FakeEntry(data=r2["data"],options=r2["options"]); h.hass.config_entries.entries.append(e); d=solved(h,e)
    miss=[k for k in want if k!="prefill_device" and k not in got]; lost=[k for k in got if cfg.get(k)!=got[k]]
    h2=new(); device(h2); f=flow(h2); r=run(f.async_step_user(None)); r=submit(f,"user",r,USER); r=submit(f,"price_sensor",r,PRICE); r=submit(f,"user_sensors",r,nest({"indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor"})); r=run(f.async_step_quick_setup(None)); r=submit(f,"device_prefill",r,{"prefill_device":"dev"}); taken="outdoor_temp_entity" in [str(m) for m in r["data_schema"].schema]
    return not miss and not lost and not any(k in before for k in got) and not taken,{"got":got,"missing":miss,"lost":lost,"offered_over_filled_slot":taken,"cop":d["pump_max_power"]["configured_max_kw"],"dhw":(d["dhw_setpoint"],d["dhw_min_temperature"],d["dhw_temperature"])}
ANS=json.dumps({"format":"hpo-suggest/1","items":[{"key":"heated_area_m2","value":210,"reason":"x"},{"key":"two_zone","value":True,"reason":"x"}]})
@t("assistant_setup.assistant_answer","step assistant_setup")
def _():
    from heatpump_optimizer import assistant as A
    import re
    h=new(); f=flow(h); f._data=dict(setup(h,"now").data); r=run(f.async_step_assistant_setup(None)); pr=r["description_placeholders"]["summary"]
    try: r2=submit(f,"assistant_setup",r,{"assistant_answer":ANS})
    except Refused as x: return False,(str(x),pr[-1500:])
    if r2["step_id"]=="device_prefill": r2=submit(f,"device_prefill",r2,{})
    got={str(m):((m.description or {}).get("suggested_value"),m.default() if callable(getattr(m,"default",None)) else None) for m in r2["data_schema"].schema if str(m) in("heated_area_m2","two_zone")}
    r3=submit(f,"assistant_setup",r,{"assistant_answer":""}); return r2["step_id"]=="quick_setup" and 210 in got["heated_area_m2"] and True in got["two_zone"] and r3["step_id"]=="finish_setup",(got,r3["step_id"])
@t("assistant_setup_ai_task.ai_task_entity","assistant_setup_ai_task.assistant_notes","step assistant_setup_ai_task","step finish_setup")
def _():
    h=new(); sent=[]
    async def gen(call): sent.append(dict(call.data)); return {"data":{"items":[{"key":"heated_area_m2","value_number":210,"reason":"x"}],"format":"hpo-suggest/1"},"conversation_id":"x"}
    h.hass.services.async_register("ai_task","generate_data",gen); h.set("ai_task.local","unknown",supported_features=1); f=flow(h); f._data=dict(setup(h,"now").data)
    menu=run(f.async_step_finish_setup()); r=run(f.async_step_assistant_setup_ai_task(None))
    try: r2=submit(f,"assistant_setup_ai_task",r,{"assistant_notes":"three floors, sauna","ai_task_entity":"ai_task.local"})
    except Refused as x: return False,(str(x),sent)
    if r2["step_id"]=="device_prefill": r2=submit(f,"device_prefill",r2,{})
    got={str(m):((m.description or {}).get("suggested_value"),m.default() if callable(getattr(m,"default",None)) else None) for m in r2["data_schema"].schema if str(m) in("heated_area_m2","two_zone")}
    return sent and sent[0].get("entity_id")=="ai_task.local" and "sauna" in str(sent[0]) and 210 in got["heated_area_m2"] and "sauna" not in str(f._data) and "assistant_setup_ai_task" in menu["menu_options"],(got,list(menu["menu_options"]),str(sent)[:200])
def zones(zs,states,after=None,house={},temps={}):
    h=new(**house); [h.set(a,b,**TC) for a,b in states.items()]; f=flow(h); r=run(f.async_step_user(None)); r=submit(f,"user",r,USER); r=submit(f,"price_sensor",r,PRICE); r=submit(f,"user_sensors",r,nest({"indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor"}))
    r=run(f.async_step_temperature(None)); r=submit(f,"temperature",r,temps); r=run(f.async_step_thermal(None)); r=submit(f,"thermal",r,{}); r=submit(f,"zones",r,{"zone_editor":True}); s0=r["step_id"]
    ids=[x for z in zs for x in z["zone_rooms"]]
    for i,z in enumerate(zs):
        r=submit(f,"zone_groups",r,{"room_temperature_entities":ids,"zone_pick":"add"}); r=submit(f,"zone_group",r,z)
    if after: r=after(f,r)
    r=submit(f,"zone_groups",r,{"zone_pick":"done"}); s1=r["step_id"]; r=submit(f,"dhw",r,{}); r=submit(f,"weather_sensitivity",r,{}); r=run(f.async_step_setup_overview({})); e=FakeEntry(data=r["data"],options=r["options"]); h.hass.config_entries.entries.append(e); return h,e,(s0,s1)
Z=lambda l,r,**k:dict({"zone_label":l,"zone_rooms":[r],"zone_emitter":"direct","zone_area_m2":40.,"zone_loss_factor":1.},**k)
ST={"sensor.a":21.0,"sensor.b":20.0,"sensor.c":19.5}
def zp(c): return [(getattr(g,"label",None),round(getattr(g,"thermal_mass",0) or 0,3),round(getattr(g,"heat_loss",0) or 0,5)) for g in c._thermal_params.zone_groups]
def zd(zs,**k):
    h,e,s=zones(zs,ST,**k); c=coord(h,e); d=cycle(h,c); d2=cycle(h,coord(h,e)); return c,d,d2,e,s
def lab(e): return [ (g.get("label") or g.get("name")) for g in conf(e).get("zone_groups",[])]
B3=lambda **k:[Z("A","sensor.a"),Z("B","sensor.b",**k),Z("C","sensor.c")]
@t("zones.zone_editor","zone_groups.room_temperature_entities","zone_groups.zone_pick","zone_group.zone_label","zone_group.zone_rooms","step zones","step zone_groups","step zone_group")
def _():
    c,d,d2,e,s=zd(B3()); n=len(c._thermal_params.zone_groups); dup=None
    try: zones([Z("A","sensor.a"),Z("B","sensor.a")],ST); dup="accepted"
    except (Refused,Exception) as x: dup=type(x).__name__+str(x)[:120]
    return s==("zone_groups","dhw") and n==3 and lab(e)==["A","B","C"] and dup!="accepted",(s,lab(e),dup,conf(e)["zone_groups"][:1],[k for k in d["horizon"] if "zone" in k],[k for k in d if "zone" in k],str(d.get("zones"))[:300])
def zrow(name,a,b,ok,m=None):
    def f():
        v=[]
        for x in (a,b):
            c,d,d2,e,s=zd(B3(**{name:x} if x is not None else {})); v.append((round(E(d),3),round(E(d2),3),conf(e)["zone_groups"][1]))
        return ok(v),v
    T[("zone_group."+name,)]=f
def night_c():
    v=[]
    for x in (None,17.,22.):
        c,d,d2,e,s=zd(B3(zone_day_c=22.,**({"zone_night_c":x} if x else {}))); v.append((E(d),E(d2)))
    return abs(v[0][0]-v[2][0])<1e-6 and v[1][0]<v[2][0]-.05 and v[1][1]<v[2][1]-.05,v
zrow("zone_loss_factor",.5,3.,lambda v:v[0][2]!=v[1][2] and v[0][0]!=v[1][0]); zrow("zone_area_m2",20.,120.,lambda v:v[0][2]!=v[1][2] and v[0][0]!=v[1][0])
zrow("zone_day_c",18.,23.,lambda v:v[1][0]>v[0][0]+.1 and v[1][1]>v[0][1]+.1); T[("zone_group.zone_night_c",)]=lambda:night_c()
(lambda *a:0)("zone_night_c",17.,23.,lambda v:v[1][0]>v[0][0]+.05 and v[1][1]>v[0][1]+.05); zrow("zone_emitter","direct","slab",lambda v:v[0][2]!=v[1][2] and v[0][0]!=v[1][0])
@t("zone_group.zone_remove")
def _():
    def rm(f,r):
        pick=[o["value"] if isinstance(o,dict) else o for m,s in r["data_schema"].schema.items() if str(m)=="zone_pick" for o in s.config["options"]]; p=[x for x in pick if x not in("add","done")][1]; r=submit(f,"zone_groups",r,{"zone_pick":p}); return submit(f,"zone_group",r,{"zone_remove":True})
    h,e,s=zones(B3(),ST,after=rm); d=solved(h,e); return lab(e)==["A","C"],lab(e)
@t("step building","step building_describe","step building_extras","step thermal","step dhw","step weather_sensitivity","step setup_overview")
def _():
    a,b=[],[]; h=new(); e1=setup(h,"thermal",trace=a,thermal={"house_heat_loss_coefficient":.2},dhw={"dhw_enabled":True},weather_sensitivity={"wind_sensitivity_factor":.1}); h=new(); e2=setup(h,"describe",trace=b,building_describe={"heated_area_m2":90},building_extras={"heat_pump_max_power":3}); f=flow(h); f._data=conf(e1); o=run(f.async_step_setup_overview(None)); x=conf(e1); y=conf(e2)
    return x["house_heat_loss_coefficient"]==.2 and x["dhw_enabled"] and x["wind_sensitivity_factor"]==.1 and y["heated_area_m2"]==90 and y["heat_pump_max_power"]==3 and "building" in a and "sensor.indoor" in str(o["description_placeholders"]),(a,b,str(o["description_placeholders"])[:300])
def one(a):
    try: ok,v=T[a](); return a,bool(ok),str(v)
    except Exception: return a,False,traceback.format_exc()[-900:]
if __name__=="__main__":
    want=[a for a in sys.argv[1:] if not a.startswith("--")]
    with Pool(4) as p: O=p.map(one,[k for k in T if not want or any(w in n for w in want for n in k)],chunksize=1)
    for k,ok,v in O: print("CHECK",ok,"|".join(k),"::",v)
    print("RESULT rows=%d count"%sum(len(o[0]) for o in O)); print("RESULT checks=%d count"%len(O)); print("RESULT checks_failing=%d count"%sum(not o[1] for o in O)); footer()
