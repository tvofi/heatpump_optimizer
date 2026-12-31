"""D17-s2 states that reach the setup fields: weekend, presence of a fault, sensor dropout, unit, wrap of the day hours, removal, restart.

Metric: per row, the documented sentence's observable in that state against its control. Command:
PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/state_cells.py   Expected: checks_failing as in REPORT.md, exact.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4 vCPU. Perturbation: --weekday freezes SAT rows on THU -> the weekend row fails.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_ARGV=sys.argv[1:]
from flow_cells import *
from cells import H as HZ,hrs,mean
import cells
T={}
def t(n):
    def d(f): T[n]=f; return f
    return d
S2=THU if "--weekday" in _ARGV else SAT
def reborn(e):
    x=FakeEntry(data=json.loads(json.dumps(dict(e.data))),options=json.loads(json.dumps(dict(e.options)))); x.unique_id=e.unique_id; x.title=e.title; return x
def day(d,k,a,b): return [v for v,h in zip(HZ(d,k),hrs(d)) if a<=h<b]
def dhwplan(at,spec,**k):
    h=new(now=at); return solved(h,setup(h,dhw={"dhw_enabled":True,"dhw_windows":spec,"dhw_legionella_enabled":False,"dhw_cooling_rate":2.5,**k}))
@t("dhw_windows weekend selector")
def _():
    v={}
    for n,sp in {"sel":"weekdays 06:00-08:00, weekend 12:00-14:00","days":"Mo,Tu,We,Th,Fr 06:00-08:00, Sa,Su 12:00-14:00"}.items():
        for m,at in (("thu",THU),("sat",S2)): d=dhwplan(at,sp); v[n,m]=(round(min(day(d,"dhw_temp",6,8)),1),round(min(day(d,"dhw_temp",12,14)),1),d["dhw_next_window_in_hours"])
    ok=all(v[n,"thu"][0]>44.4 and v[n,"thu"][2]==6 and v[n,"sat"][2]==12 and v[n,"sat"][1]>44.4 and v[n,"sat"][0]<v[n,"thu"][0]-3 for n in("sel","days")); return ok,v
@t("dhw_windows across midnight and at Friday's midnight")
def _():
    v={}; FRI=THU+timedelta(days=1)
    for n,at,sp in (("wrap",THU,"22:00-02:00"),("fri18",FRI+timedelta(hours=18),"weekdays 06:00-08:00, weekend 08:00-10:00"),("fri18 wrap",FRI+timedelta(hours=18),"weekdays 22:00-01:00, weekend 08:00-10:00")): d=dhwplan(at,sp); v[n]=(d["dhw_in_demand_window"],d["dhw_next_window_in_hours"],round(min(day(d,"dhw_temp",8,10)),1))
    return v["wrap"][0] is True and v["fri18"][1]==14 and v["fri18"][2]>44.4 and v["fri18 wrap"][1]==4,v
@t("day_start_hour after day_end_hour (night worker)")
def _():
    h=new(indoor=20.0); 
    try: e=setup(h,temperature={"day_start_hour":18,"day_end_hour":8,"comfort_temp_day":22.,"comfort_temp_night":19.})
    except Refused as x: return True,"refused: "+str(x)
    d=solved(h,e); a,b=mean(day(d,"room",2,8)),mean(day(d,"room",13,17)); return a>b+.3,(a,b)
@t("day hours 0 and 24")
def _():
    v=[]
    for s,n in ((0,24),(7,22)):
        h=new(indoor=20.); d=solved(h,setup(h,temperature={"day_start_hour":s,"day_end_hour":n,"comfort_temp_day":22.,"comfort_temp_night":18.5})); v.append((mean(day(d,"room",4,6)),mean(day(d,"room",22,24))))
    return v[0][0]>v[1][0] and v[0][1]>v[1][1],v
@t("comfort_weight 5/10/20 monotone, room deviation")
def _():
    v=[]
    for w in (1,5,10,20): h=new(); v.append(cells.dev(solved(h,setup(h,thermal={"comfort_weight":w}))))
    return v[0]>v[1]>v[2]>v[3],v
@t("optimization_interval drives the refresh timer")
def _():
    v=[]
    for m in (10,45,120): h=new(); c=coord(h,setup(h,thermal={"optimization_interval":m})); v.append((m,c.update_interval.total_seconds()/60))
    return all(a==b for a,b in v),v
@t("indoor/outdoor/tank sensors in degF")
def _():
    F=dict(unit_of_measurement="°F",device_class="temperature"); h=new(); [h.set(a,b,**F) for a,b in (("sensor.i",68.0),("sensor.o",23.0),("sensor.t",122.0))]
    d=solved(h,setup(h,user_sensors={"indoor_temp_entity":"sensor.i","outdoor_temp_entity":"sensor.o","dhw_temp_entity":"sensor.t"},dhw={"dhw_enabled":True})); g=(d["indoor_temperature"],d["outdoor_temperature"],d["dhw_temperature"]); return all(abs(a-b)<.05 for a,b in zip(g,(20,-5,50))),g
@t("indoor sensor unavailable: the model carries on")
def _():
    h=new(); h.set("sensor.i",20.0,**TC); e=setup(h,user_sensors={"indoor_temp_entity":"sensor.i"}); c=coord(h,e); d=cycle(h,c); h.set("sensor.i","unavailable"); d2=cycle(h,c,THU+timedelta(minutes=30)); return d2["optimization_status"]=="optimal" and d2["indoor_temperature"] is not None and 18<d2["indoor_temperature"]<22,(d["indoor_temperature"],d2["indoor_temperature"],d2["optimization_status"],d2["input_health"])
@t("solar_radiation sensor: now only, later sun from the source")
def _():
    v=[]
    for x in (0,700): h=new(); h.set("sensor.sun",x,unit_of_measurement="W/m²",device_class="irradiance"); d=solved(h,setup(h,user_sensors={"solar_radiation_entity":"sensor.sun"})); v.append((d["solar_heat_gain"],HZ(d,"solar_gain")[0],max(HZ(d,"solar_gain")[16:])))
    return v[1][0]>0 and v[1][2]==0,v
@t("fault for 10 min suspends the switch write until it clears; under 10 min does not")
def _():
    h=new(outdoor=6.,fc_out=6.); log=[]; h.hold("switch.hp","on",THU-timedelta(hours=5)); h.hold("binary_sensor.f","on",THU-timedelta(minutes=3))
    async def sw(c): log.append((h.now.strftime("%H:%M"),c.service)); h.hold("switch.hp","on" if c.service=="turn_on" else "off",h.now)
    for s in ("turn_on","turn_off"): h.hass.services.async_register("switch",s,sw)
    c=coord(h,setup(h,user_sensors={"heat_pump_switch_entity":"switch.hp","heat_pump_fault_entity":"binary_sensor.f"})); cycle(h,c); n0=len(log)
    h.hold("switch.hp","on",THU-timedelta(hours=5)); cycle(h,c,THU+timedelta(minutes=30)); n1=len(log); h.hold("binary_sensor.f","off",THU+timedelta(minutes=50)); d=cycle(h,c,THU+timedelta(minutes=60)); return (n0,n1,len(log))==(1,1,2),(log,n0,n1,len(log),d["learner_freeze_reason"])
@t("switch role as input_boolean and climate")
def _():
    v={}
    for dom,on in (("input_boolean","on"),("climate","heat")):
        h=new(outdoor=6.,fc_out=6.); log=[]; eid=dom+".hp"; h.hold(eid,on,THU-timedelta(hours=5))
        async def sw(c): log.append((c.domain,c.service))
        for s in ("turn_on","turn_off"): h.hass.services.async_register(dom,s,sw)
        cycle(h,coord(h,setup(h,user_sensors={"heat_pump_switch_entity":eid}))); v[dom]=log
    return all(v[k]==[(k,"turn_off")] for k in v),v
@t("floor return: 12 K rule waived for a radiator loop derived from the building")
def _():
    v={}
    for em in ("floor","radiators"):
        h=new(); h.set("sensor.fr",38,**TC); d=solved(h,setup(h,"describe",user_sensors={"floor_return_temp_entity":"sensor.fr"},building_describe={"lower_floor_emitter":em})); v[em]=(d["slab_temperature"],d["floor_return_temperature"])
    return v["floor"][0]<30 and v["radiators"][0]>30,v
@t("reconfigure: a cleared sensor is removed, an untouched one and later options are kept")
def _():
    h=new(); h.set("sensor.t",50,**TC); e=setup(h,user_sensors={"dhw_temp_entity":"sensor.t"},dhw={"dhw_enabled":True,"dhw_setpoint":58},temperature={"target_temperature":20.5}); f=flow(h,{"source":"reconfigure","entry_id":e.entry_id}); r=run(f.async_step_reconfigure(None)); r=submit(f,"user",r,{"name":"New"}); r=submit(f,"price_sensor",r,{}); r=submit(f,"user_sensors",r,{"dhw_temp_entity":CLEAR}); c=conf(e); d=solved(h,e)
    return not c.get("dhw_temp_entity") and c["indoor_temp_entity"]=="sensor.indoor" and c["dhw_setpoint"]==58 and c["target_temperature"]==20.5 and e.title=="New" and d["dhw_temperature"] is None,(c.get("dhw_temp_entity"),c["dhw_setpoint"],e.title,d["dhw_temperature"])
@t("zone day target empty follows the house")
def _():
    v=[]
    for tgt in (20.,22.5):
        h,e,s=zones(B3(),ST,temps={"comfort_temp_day":tgt}); v.append(E(solved(h,e)))
    h,e,s=zones([dict(z,zone_day_c=22.5) for z in B3()],ST,temps={"comfort_temp_day":20.,"comfort_temp_night":19.5}); h2,e2,_=zones([dict(z,zone_day_c=22.5,zone_night_c=19.5) for z in B3()],ST,temps={"comfort_temp_day":20.}); v+=[E(solved(h,e))]; return v[1]>v[0]+.5,v
@t("zones replace the two-zone choice; all removed gives it back")
def _():
    def rm(f,r):
        for _ in range(3):
            pick=[o["value"] for m,s in r["data_schema"].schema.items() if str(m)=="zone_pick" for o in s.config["options"]]; p=[x for x in pick if x not in("add","done")][0]; r=submit(f,"zone_groups",r,{"zone_pick":p}); r=submit(f,"zone_group",r,{"zone_remove":True})
        return r
    h,e,s=zones(B3(),ST); a=coord(h,e)._thermal_params; h,e2,s=zones(B3(),ST,after=rm); b=coord(h,e2)._thermal_params; h=new(); c=coord(h,setup(h))._thermal_params; return len(a.zone_groups)==3 and not b.zone_groups and b.two_zone_enabled==c.two_zone_enabled and abs(b.heat_loss_coefficient-c.heat_loss_coefficient)<1e-9,(len(a.zone_groups),conf(e2).get("zone_groups"),b.two_zone_enabled)
@t("zone areas and loss factors: only the proportions count")
def _():
    v=[]
    for k in (1,3): h,e,s=zones([dict(z,zone_area_m2=a*k) for z,a in zip(B3(),(40.,20.,30.))],ST); v.append(round(E(solved(h,e)),2))
    for k in (1,2): h,e,s=zones([dict(z,zone_loss_factor=a*k) for z,a in zip(B3(),(1.,1.5,.8))],ST); v.append(round(E(solved(h,e)),2))
    return v[0]==v[1] and v[2]==v[3],v
@t("zone with no emitter")
def _():
    v={}
    try: zones(B3(zone_emitter="none"),ST); v["no target"]="accepted"
    except Refused as x: v["no target"]=str(x)
    for n,z in {"none":dict(zone_emitter="none",zone_day_c=22.),"none+18":dict(zone_emitter="none",zone_day_c=18.)}.items(): h,e,s=zones(B3(**z),ST); v[n]=round(E(solved(h,e)),2)
    return v["none+18"]<v["none"]-.5 and v["no target"]!="accepted",v
@t("restart keeps every flow-only row (JSON round trip, new coordinator)")
def _():
    tibber_on(); st=[("sensor.top",80,TC),("sensor.bot",60,TC),("sensor.buf",40,TC)]; v={}; ok=True
    def chk(n,h,e,keys):
        nonlocal ok
        a=solved(h,e); r=reborn(e); h.hass.config_entries.entries[:]=[r]; b=solved(h,r); same=all(str(a.get(k))==str(b.get(k)) for k in keys) and abs(E(a)-E(b))<.05 and r.title==e.title; ok&=same; v[n]=(same,E(a),E(b))
    h,e=quick({"buffer_tank_temp_entity":"sensor.buf"},st,wood_furnace=True,wood_buffer_tank=True,wood_tank_top_entity="sensor.top",wood_tank_bottom_entity="sensor.bot",buffer_tank=True,two_zone=True,dhw_tank=True); chk("quick",h,e,("external_heat","two_zone_enabled","dhw_enabled","dhw_setpoint"))
    h=new(); chk("tibber",h,tib_entry(h),("current_price","prices_available")); h=new(); chk("weather",h,setup(h,"now",user={"name":"C"}),("weather_forecast_available",)); h,e,s=zones(B3(zone_day_c=22.5),ST); chk("zones",h,e,("comfort_temp_day",)); return ok,v
def one(a):
    try: ok,v=T[a](); return a,bool(ok),str(v)
    except Exception: return a,False,traceback.format_exc()[-900:]
if __name__=="__main__":
    want=[a for a in _ARGV if not a.startswith("--")]
    with Pool(4) as p: O=p.map(one,[k for k in T if not want or any(w in k for w in want)],chunksize=1)
    for k,ok,v in O: print("CHECK",ok,k,"::",v)
    print("RESULT checks=%d count"%len(O)); print("RESULT checks_failing=%d count"%sum(not o[1] for o in O)); footer()
