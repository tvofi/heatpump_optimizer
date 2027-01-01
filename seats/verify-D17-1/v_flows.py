"""verify-D17-1, own harness for s1-71, s2-71, s2-72, s2-73 (form-level findings).
Run from the baseline root: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_flows.py
s1-71: of 2 source errors x 3 ways a brief can fail, how many shown errors still name the source mistake.
s2-71: over PHYSICALLY POSSIBLE readings (heat pump capacity 3-30 kW stated in W; 308-343 K setpoints), how many wrong
       suggestions reach the form; and over all W values, the largest that reaches it.
s2-72: probe keys stored when both wood answers are no; the same with no probe picked (control).
s2-73: dhw off: which single-field edits of the default form are refused; dhw on for comparison; defaults untouched (control).
"""
import vcommon as V, asyncio, json, traceback
from datetime import datetime, timezone
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import entity_registry as er
from heatpump_optimizer import config_flow as CF, const as C, quick_setup as Q, wood_fuel
from homeassistant.config_entries import ConfigEntryState
R=asyncio.run
T0=datetime(2026,1,12,10,tzinfo=timezone.utc)
def s71():
    bad={"bogus_enum":{C.CONF_COMPRESSOR_MODULATION:"NOPE"},"text_number":{C.CONF_HEAT_PUMP_MAX_POWER:"seven"},"nan_number":{C.CONF_HEAT_PUMP_MAX_POWER:float("nan")},"healthy":{}}
    for n,b in bad.items():
        row=[]
        for inp in ({"assistant_answer":"{}","ai_task_entity":"ai_task.other"},{"assistant_answer":"","ai_task_entity":""}):
            h=FakeHass({"sensor.indoor":FakeState("20",last_updated=T0),"ai_task.x":FakeState("idle",attributes={"supported_features":1},last_updated=T0),"ai_task.other":FakeState("idle",attributes={"supported_features":1},last_updated=T0)}); h.config.language="en"
            e=FakeEntry(data={C.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",**b},entry_id="a"+n); e.state=ConfigEntryState.LOADED; h.config_entries.entries.append(e)
            f=CF.HeatPumpOptimizerOptionsFlow(e); f.hass=h
            r=R(f.async_step_assistant(inp)); row.append((r.get("errors"),(r.get("description_placeholders") or {}).get("refused_fields")))
        print("s1-71",n,row); print(f"RESULT s1_71_source_error_shown_{n}={sum(str((x[0] or {}).get('base')) in('assistant_one_source','assistant_no_source') for x in row)} of 2")
def prefill(unit,val,role):
    eid,uid,nm,dom,dc,key={"cap":("sensor.hp_unit_capacity","c","Unit capacity","sensor","power",C.CONF_HEAT_PUMP_MAX_POWER),"set":("number.hp_dhw_setpoint","s","DHW setpoint","number",None,C.CONF_DHW_SETPOINT)}[role]
    h=FakeHass({eid:FakeState(str(val),attributes={"unit_of_measurement":unit})})
    er.async_get(h).add(eid,unique_id=uid,device_id="d",platform="other",original_name=nm,original_device_class=dc,unit_of_measurement=unit)
    f=CF.HeatPumpOptimizerConfigFlow(); f.hass=h; f.context={}; f._data={C.CONF_HEAT_PUMP_COP_NOMINAL:3.5,C.CONF_HEAT_PUMP_MAX_POWER:5.0,C.CONF_DHW_SETPOINT:52.0}
    r=R(f.async_step_device_prefill({"prefill_device":"d"}))
    return next(((m.description or {}).get("suggested_value") for m in r["data_schema"].schema if str(m)==key),None)
def s271():
    W=[3000,5000,8000,11000,14000,16000,22000,30000]; K=[308,313,318,323,328,333,343]
    a=[(w,prefill("W",w,"cap")) for w in W]; b=[(k,prefill("K",k,"set")) for k in K]
    print("s2-71 W",a,"\n      K",b); print(f"RESULT s2_71_wrong_from_possible_readings={sum(x[1] is not None for x in a+b)} of {len(a+b)}")
    hit=[w for w in (1,2,5,10,20,40,60,80,100,120,150,175,200,300,500,1000,2000) if prefill("W",w,"cap") is not None]; print("s2-71 W values that reach the form",hit)
    print(f"RESULT s2_71_largest_W_suggested={max(hit) if hit else None} W")
    kw=[(w/1000,prefill("kW",w/1000,"cap")) for w in W]; print("s2-71 control kW",kw); print("s2-71 control 55 degC",prefill("°C",55,"set"))
async def quick(probes,tank=False,furn=False):
    h=FakeHass({"weather.home":FakeState("cloudy",attributes={"temperature":2.0,"forecast":[]}),"sensor.p":FakeState("0.8",attributes={"raw_today":[{"start":"2026-01-05T00:00:00+00:00","value":.8}]}),"sensor.t":FakeState("65",attributes={"unit_of_measurement":"°C"}),"sensor.b":FakeState("55",attributes={"unit_of_measurement":"°C"})})
    f=CF.HeatPumpOptimizerConfigFlow(); f.hass=h; f.context={}
    await f.async_step_user({"name":"x",C.CONF_PRICE_SOURCE:C.PRICE_SOURCE_ENTITY,C.CONF_WEATHER_ENTITY:"weather.home"}); await f.async_step_price_sensor({C.CONF_PRICE_ENTITY:"sensor.p"})
    await f.async_step_user_sensors({"indoor":{},"solar":{},"plant":{}}); await f.async_step_quick_setup(); await f.async_step_device_prefill({})
    a={Q.FIELD_TWO_ZONE:False,Q.FIELD_BUFFER_TANK:False,Q.FIELD_DHW_TANK:True,Q.FIELD_WOOD_FURNACE:furn,Q.FIELD_WOOD_BUFFER_TANK:tank,C.CONF_BUILDING_STRUCTURE:"timber_slab",C.CONF_BUILDING_ERA:"1980_2005",C.CONF_BUILDING_FOUNDATION:"none",C.CONF_HEATED_AREA:140.0,C.CONF_UPPER_EMITTER:"radiators",C.CONF_LOWER_EMITTER:"floor",**({C.CONF_WOOD_TANK_TOP_ENTITY:"sensor.t",C.CONF_WOOD_TANK_BOTTOM_ENTITY:"sensor.b"} if probes else {})}
    r1=await f.async_step_quick_setup(a); asked=[r1.get("step_id"),r1.get("errors"),{str(m):(m.default() if callable(getattr(m,"default",None)) else None,(m.description or {}).get("suggested_value")) for m in r1["data_schema"].schema if "wood" in str(m)} if r1.get("data_schema") else None]
    if r1.get("step_id")=="quick_setup": await f.async_step_quick_setup(a)
    await f.async_step_finish_now(); e=await f.async_step_setup_overview({}); return {**e["data"],**e["options"]},asked
def s272():
    for n,p in (("probes",True),("no_probes",False)):
        m,asked=R(quick(p)); print("s2-72",n,"first submit ->",asked); print({k:v for k,v in m.items() if "wood" in k},"furnace stored",m.get(C.CONF_WOOD_FURNACE_ENABLED),"inferred",wood_fuel.wood_furnace_inferred(m),"answers",Q.stored_answers(m))
        print(f"RESULT s2_72_probe_keys_stored_{n}={sum(bool(m.get(k)) for k in Q.WOOD_PROBES)} count")
def s273():
    def sub(**k):
        f=CF.HeatPumpOptimizerConfigFlow(); f.hass=FakeHass(); f.context={}
        form=R(f.async_step_dhw(None)); d={}
        for m in form["data_schema"].schema:
            v=(m.description or {}).get("suggested_value") if getattr(m,"description",None) else None
            if v is None and callable(getattr(m,"default",None)): v=m.default()
            if v is not None: d[str(m)]=v
        d.update(k); r=R(f.async_step_dhw(d)); return (r.get("errors") or None),r.get("step_id")
    E=[("defaults",{}),("setpoint 45",{C.CONF_DHW_SETPOINT:45.0}),("setpoint 48",{C.CONF_DHW_SETPOINT:48.0}),("min 50",{C.CONF_DHW_MIN_TEMP:50.0}),("windows cleared",{C.CONF_DHW_WINDOWS:""}),("windows -",{C.CONF_DHW_WINDOWS:"-"}),("windows none",{C.CONF_DHW_WINDOWS:"none"}),("tank 0",{C.CONF_DHW_TANK_VOLUME:0})]
    off=[(n,sub(**{C.CONF_DHW_ENABLED:False,**k})) for n,k in E]; on=[(n,sub(**{C.CONF_DHW_ENABLED:True,**k})) for n,k in E]
    print("s2-73 off",off,"\n      on ",on); print(f"RESULT s2_73_refused_while_off={sum(bool(x[1][0]) for x in off)} of {len(E)}"); print(f"RESULT s2_73_refused_defaults_off={int(bool(off[0][1][0]))} count")
for fn in (s71,s271,s272,s273):
    try: fn()
    except Exception: traceback.print_exc(file=V.sys.stdout)
V.footer()
