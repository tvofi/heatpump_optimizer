"""D6-s6-04, -07, -10, -12 and floor-word / label rows.
04: full optimize() with/without only the supply temperature sensor assigned (flow_curve_cop off): DHW kWh, cost, COP.
07: repair fix flow with entity max 50 / disinfection 65: stated target vs written value.
12: every sensor/binary_sensor entity built by the platforms; attributes searched for a sentinel put in data['dhw_disinfection_switch'].
10: cited names vs the set of German labels/titles/options.
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 h_misc.py"""
import asyncio, json, logging
logging.disable(logging.CRITICAL)
from datetime import datetime, timezone
import numpy as np, profiles as PR
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry
from plants import _LC_DATA
from heatpump_optimizer import optimizer as O, thermal_model as TM, repairs, setpoint_check, const as K
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
# 04
n=96; start=datetime(2026,1,14); prices=np.asarray(PR.prices("winter_typical",start))[:n]
def solve(extra):
    p=TM.ThermalParameters.from_config(PR.house(**extra))
    r=O.HeatPumpOptimizer(TM.ThermalModel(p),O.OptimizationConfig()).optimize(inputs=PR.solve_inputs(
        initial_state=TM.ThermalState(room_temperature=21.0,slab_temperature=23.0,outdoor_temperature=-5.0,dhw_temperature=47.0),
        prices=prices,outdoor_temps=np.full(n,-5.0),wind_speeds=np.full(n,2.0),precipitation=np.zeros(n),solar_radiation=np.zeros(n),start_time=start))
    return p,r
p0,r0=solve({}); p1,r1=solve({"heat_pump_supply_temp_entity":"sensor.supply"})
a,b=np.array(r0.dhw_power_schedule),np.array(r1.dhw_power_schedule)
print(f"RESULT s04 flow_curve_cop={p1.flow_curve_cop} dhw_kwh {a.sum()*0.25:.3f} -> {b.sum()*0.25:.3f} steps_changed={int((abs(a-b)>1e-6).sum())}")
for f in ("total_cost","predicted_cost","expected_cost"):
    if hasattr(r0,f): print(f"RESULT s04 {f} {getattr(r0,f):.3f} -> {getattr(r1,f):.3f}")
# 07
async def fix(mx,dis):
    attrs={"min":35,"max":mx,"step":1,"unit_of_measurement":"°C"}
    h=FakeHass({"number.s":FakeState("45",attributes=attrs),"sensor.dhw":FakeState("44",unit="°C",last_updated=datetime.now(timezone.utc))}); w=[]
    async def sv(call): w.append(call.data["value"]); h.states.set("number.s",FakeState(str(call.data["value"]),attributes=attrs))
    h.services.async_register("number","set_value",sv)
    c=C(h,FakeEntry(data={**_LC_DATA,"dhw_temp_entity":"sensor.dhw","dhw_tank_volume":200.0,"dhw_setpoint_entity":"number.s",
        "dhw_legionella_enabled":True,"dhw_legionella_temperature":dis},entry_id=f"m{mx}"))
    setpoint_check.evaluate(c); i=[x for x in h.issues if x[1]==setpoint_check.ISSUE_DHW][0]
    fl=await repairs.async_create_fix_flow(h,i[1],i[2]["data"]); fl.hass,fl.data=h,i[2]["data"]
    ph=(await fl.async_step_init())["description_placeholders"]; await fl.async_step_confirm({}); setpoint_check.evaluate(c)
    return ph["target"],w,any(x[1]==setpoint_check.ISSUE_DHW for x in h.issues)
for mx,dis in ((50,65.0),(55,60.0),(70,60.0)):
    t,w,left=asyncio.run(fix(mx,dis)); print(f"RESULT s07 max={mx} disinfection={dis} stated={t} written={w} notice_left={left}")
# 12
from heatpump_optimizer import sensor, binary_sensor
import heatpump_optimizer as I
async def ents():
    h=FakeHass({"sensor.dhw":FakeState("50",unit="°C",last_updated=datetime.now(timezone.utc)),"switch.dis":FakeState("on")}); h.bus.async_fire=lambda *a,**k:None
    e=FakeEntry(data={**_LC_DATA,"dhw_enabled":True,"dhw_temp_entity":"sensor.dhw","dhw_disinfection_switch_entity":"switch.dis"},entry_id="m12")
    c=C(h,e); e.runtime_data=c
    c.data={**(c.data or {}),"dhw_disinfection_switch":{"state":"SENTINEL_ZZ","entity_id":"switch.dis","mode":"observe"}}
    c.last_update_success=True
    out=[]
    for mod in (sensor,binary_sensor): await mod.async_setup_entry(h,e,lambda es,*a,**k: out.extend(es))
    hits,errs,dhw=[],0,0
    for x in out:
        try: txt=repr((getattr(x,"native_value",None) if hasattr(x,"native_value") else None, x.extra_state_attributes))
        except Exception as ex: errs+=1; print("err",type(x).__name__,ex); continue
        dhw+='dhw' in type(x).__name__.lower() or 'DHW' in type(x).__name__
        if "SENTINEL_ZZ" in txt: hits.append(type(x).__name__)
    return len(out),errs,dhw,hits
print("RESULT s12 entities,errors,dhw_named,hits",asyncio.run(ents()))
# 10
def fl(x,p=""):
    for k,v in x.items():
        if isinstance(v,dict): yield from fl(v,p+k+"/")
        else: yield p+k,v
D=dict(fl(json.load(open("custom_components/heatpump_optimizer/translations/de.json"))))
labels={v for k,v in D.items() if "/data/" in k or k.endswith(("/name","/title")) or "/menu_options/" in k or "/options/" in k and k.startswith("selector") or "/state/" in k}
for q in ("Steuerung der Pumpenaufgabe","Wärmepumpen-Betriebssteuerung","Model Restart Advisor","schließt Warmwasser ein","Typ Verschiebung"):
    print(f"RESULT s10 {q!r} exact_label={q in labels} substring_of={[v for v in labels if q in v][:3]} cited_in={[k.split('/')[-1] for k,v in D.items() if q in v]}")
