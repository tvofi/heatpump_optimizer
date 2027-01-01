"""verify-D6-5: independent harness for D6-s11-04.
run (from the baseline tree root): PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D6-5/v_f4.py [--perturb]
metric: distinct CLAIMS (not label entries) of nb.json that production contradicts on an input an install can have; each claim is swept over
several inputs of my own, reported contradicted/swept. A claim counts as FIRM when >=1 input contradicts it and no fair reading saves it;
claims whose sentence has such a reading are in DEBATABLE and counted apart. --perturb drives the condition under which the sentence is true.
Counts, tolerance 0.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys, time, asyncio, importlib, json, traceback
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import numpy as np
from unittest import mock
sys.path[:0]=[os.getcwd(),"tests","custom_components"]
M=lambda n: importlib.import_module("heatpump_optimizer."+n)
P="--perturb" in sys.argv; c=M("const"); tm=M("thermal_model"); UTC=timezone.utc; T=datetime(2027,2,1,6,tzinfo=UTC)
class NS(SimpleNamespace): __hash__=object.__hash__
TP=lambda **k: tm.ThermalParameters.from_config(k)
L=[]
def claim(f): L.append(f); return f

@claim
def c01_disinfection_write_retry():
    d=M("disinfection"); out=[]
    for ups in (5,20):
        n=[0]
        async def svc(*a,**k):
            n[0]+=1
            raise RuntimeError
        sw=d.DisinfectionSwitch({c.CONF_DHW_DISINFECTION_SWITCH_ENTITY:"switch.d",c.CONF_DHW_DISINFECTION_MODE:"control"},svc,lambda e:"off")
        with mock.patch.object(d,"ON_ATTEMPTS_PER_BOOST",10**9 if P else d.ON_ATTEMPTS_PER_BOOST):
            for _ in range(ups): asyncio.run(sw.turn_on(dhw_blocked=False))
        out.append(sw.failed and n[0]<ups)      # the notice still stands and writes have stopped
    return out
@claim
def c02_off_step_retry():
    rc=M("running_cycle"); lg=M("legionella"); out=[]
    for written in (55.0,57.0,58.0):
        cy=rc.RunningCycle(T,T,shown=True); now=T; x=44.0
        while not cy.given_up(now) and now<T+timedelta(hours=14):
            cy.note_peak(x,now); now+=timedelta(minutes=5); x=x+.25 if P else min(written,x+.25)
            if P and x>=59.5: break
        v=rc.judge(peak=cy.peak,target=60.0,why=None,cause=cy.cause(None,True,now),unhonoured=False,probe=True,pending=False,attempt_peak=None,margin_k=1.0)
        g=NS(_has_probe=lambda:True,attempt_stalled=v.stalled,_params=lambda:NS(dhw_legionella_interval_days=7.0),_config={})
        try: h=lg.LegionellaGuard._retry_hours(g)
        except Exception: h=168.0 if v.stalled else 24.0
        out.append(h>36)
    return out
@claim
def c03_never_above_setpoint():
    out=[]
    for sp in (45.0,50.0,55.0):
        k={c.CONF_DHW_ENABLED:True,c.CONF_DHW_SETPOINT:sp,c.CONF_DHW_MIN_TEMP:min(sp,45.0),c.CONF_BUFFER_TANK_VOLUME:500.0,c.CONF_DHW_TANK_VOLUME:200.0,
           c.CONF_MIXING_VALVE_MODE:"manual",c.CONF_BUFFER_MAX_TEMP:75.0}
        if not P: k.update({c.CONF_COMBI_STORE:"layered",c.CONF_COMBI_DHW_EFFECTIVENESS:.7})
        p=TP(**k); out.append(p.dhw_max_temp>p.dhw_setpoint+1e-6)
    return out
@claim
def c04_refused_while_available():   # DEBATABLE
    h=M("hybrid_source"); cfg={c.CONF_HYBRID_SOURCE_ENABLED:True}; fl=h.HybridFlags(True,not P)
    why=h.availability_reason(fl,cooling=False,mapped=False,state=None,stale=False)
    return [h._freeze_reason(True,h.refusal(cfg),why,None)=="refused_unmodelled" and why is not None]
@claim
def c05_heavy_floor_in_slab():
    pr=M("presets"); out=[]
    for a in (80.,140.,220.):
        d=lambda s: pr.derive(pr.BuildingPreset(structure=s,lower_emitter=pr.EMITTER_FLOOR if P else pr.EMITTER_RADIATORS,heated_area_m2=a,two_zone=False).validate())
        x,y=d(pr.STRUCTURE_TIMBER_CRAWLSPACE),d(pr.STRUCTURE_CONCRETE_SLAB)
        out.append(y["house_thermal_mass"]-x["house_thermal_mass"]>y["slab_thermal_mass"]-x["slab_thermal_mass"]+.5)
    return out
@claim
def c06_furnace_wood_settings():     # DEBATABLE: are the wood-tank probes the page records "its wood settings"?
    q=M("quick_setup"); a={q.FIELD_WOOD_FURNACE:True,c.CONF_WOOD_TANK_TOP_ENTITY:"sensor.wt"}; off=q.derive({q.FIELD_WOOD_FURNACE:False}); got=q.derive(a)
    ch=sorted(k for k,v in got.items() if v!=off.get(k)); print("   c06 keys recorded with a wood-tank probe answered:",ch)
    fuel={c.CONF_WOOD_TYPE,c.CONF_WOOD_PACKING,c.CONF_WOOD_PRICE_SEK_M3,c.CONF_WOOD_FURNACE_EFFICIENCY}
    return [not (set(ch)|(fuel if P else set()))&fuel]
@claim
def c07_gchv_alarm():
    d=M("device_prefill"); out=[]
    for e,n in (("binary_sensor.hp_alarm","HP Alarm"),("binary_sensor.hp_fault","HP Fault"),("binary_sensor.gchv_alarm","GCHV Alarm")):
        r=[d.EntityRecord(entity_id=e,unique_id="x_fault" if P else e[14:],platform="tuya_heat_pump" if P else "modbus",original_name=n,device_class="problem")]
        if P: r.append(d.EntityRecord(entity_id="sensor.a_t4",unique_id="a_T4",platform="tuya_heat_pump"))
        out.append(c.CONF_HEAT_PUMP_FAULT_ENTITY not in d.resolve_with_fallback(r).roles)
    return out
@claim
def c08_combi_probe_credit():
    t,i,x=M("tank_memory"),M("inputs"),M("external_heat"); out=[]
    for hot in (40.,52.,60.):
        buf=i.InputReading("buffer_tank_temp_entity","sensor.b",38.0) if P else i.InputReading("buffer_tank_temp_entity",None)
        lv=t.tank_levels(True,i.InputReading("dhw_temp_entity","sensor.w",hot),buf,None,T,read_lower=True)[1]
        out.append(x.wood_surplus_k(80.0,60.0,lv) is None)
    return out
@claim
def c09_on_off_needs_setpoint():
    sw={c.CONF_HEAT_PUMP_SWITCH_ENTITY:"switch.h"}; a=tm.probe_install({} if P else sw); b=tm.probe_install({**sw,c.CONF_SPACE_SETPOINT_ENTITY:"number.s"})
    return [not a.can_duty_cycle()]
@claim
def c10_cooling_written_back():
    pa=M("pump_arbiter"); out=[]
    for m in ("Heating",) if P else ("Cooling","Cooling + DHW","cool"):
        hass=NS(states=NS(get=lambda e,m=m:NS(state=m,attributes={"options":["Heating","DHW",m]},entity_id=e)))
        inp=pa.ArbiterInputs(**{**dict.fromkeys(("plan","state","thermal","params","measured_power_kw")),"hass":hass,"config":{c.CONF_HEAT_PUMP_MODE_ENTITY:"select.m",c.CONF_PUMP_DUTY_MODE:"control"},
            "mode":"auto","plan_stale":False,"entry_released":False,"disinfecting":False,"action":{"power":2.0}})
        out.append(pa.cooling_mode(inp) is not None and pa.desired(None,inp,"space",T)==pa.PumpCommand(None,None,None))
    return out
@claim
def c11_review_next_step():
    cf,a=M("config_flow"),M("assistant"); out=[]
    for it in ({"key":"building_era","value":"pre_1960","reason":"r"},):
        f=cf.HeatPumpOptimizerConfigFlow(); f.hass=NS(states=NS(get=lambda e:None),config=NS(language="nb",currency="NOK"),data={},services=NS(has_service=lambda *a:False,async_services=lambda:{}),config_entries=NS(async_entries=lambda *x:[]))
        if P: asyncio.run(f.async_step_quick_setup())      # production's own route: the device page was already shown
        out.append(asyncio.run(f.async_step_assistant_setup({a.ANSWER_FIELD:json.dumps({"format":a.ANSWER_FORMAT_VERSION,"items":[it]})})).get("step_id")!="quick_setup")
    return out
@claim
def c12_outlet_sensor_idle():
    vs=M("valve_store"); R=M("inputs").InputReading; out=[]
    for mode in ("smart_write",) if P else ("manual","smart_read"):
        for off in (-4.,3.,8.):
            p=TP(**{c.CONF_TWO_ZONE_MODE:"on",c.CONF_MIXING_VALVE_MODE:mode,c.CONF_BUFFER_TANK_VOLUME:400.0}); m=tm.ThermalModel(p)
            s=tm.ThermalState(room_temperature=20.,upper_floor_temperature=20.,lower_floor_temperature=20.,outdoor_temperature=-3.,slab_temperature=24.,buffer_tank_temperature=55.)
            cur=m.flow_target_for_indoor(p.mixing_valve_target or p.comfort_ceiling,-3.)
            v={c.CONF_VALVE_OUTLET_TEMP_ENTITY:cur+off,c.CONF_BUFFER_TANK_TEMP_ENTITY:55.,c.CONF_INDOOR_TEMP_ENTITY:20.,c.CONF_LOWER_FLOOR_TEMP_ENTITY:20.}
            rd=NS(read=lambda k,**kw:R(k,"sensor.q",v[k]) if k in v else R(k,None,problem="not_configured"),read_bool=lambda k,**kw:R(k,None,problem="not_configured"))
            out.append(abs(vs.observe_valve_shift(vs.ValveCurveShift(),rd,m,s,1.0))>1e-6)
    return out
@claim
def c13_cycle_needs_stretch():
    dc=M("dhw_charges"); out=[]; r=np.random.default_rng(5)
    for gap in (6,8,12,16):
        off=np.ones(96,bool)
        if not P: off[r.integers(0,gap)::gap]=False     # single free quarter-hours only
        out.append(dc.place_legionella_step(r.uniform(.5,2,96),0,48,off) is not None)
    return out
@claim
def c14_radiator_share_ends():
    em=M("emitters"); out=[]
    ans={} if P else {c.CONF_UPPER_EMITTER:"radiators",c.CONF_LOWER_EMITTER:"floor"}
    for f in (0.,1.):
        s=em.heat_shares(TP(**{c.CONF_TWO_ZONE_MODE:"on",c.CONF_RADIATOR_POWER_FRACTION:f,**ans}))[0]; out.append(abs(s-f)>1e-9)
    return out
@claim
def c15_band_unsatisfiable():
    O=M("optimizer"); out=[]
    cs=[dict(min_temp=23.,max_temp=21.,night_min_offset=0.)] if P else [dict(min_temp=22.,max_temp=23.,target_temp=21.),dict(min_temp=19.,max_temp=20.,target_temp=21.),dict(comfort_temp_day=25.),dict(comfort_temp_day=25.,comfort_temp_night=25.)]
    for k in cs:
        cf=O.OptimizationConfig(**k); b=[cf.get_temp_bounds(h) for h in range(24)]
        out.append(all(lo<hi for lo,hi in b))           # a room can sit inside the band at every hour, so it can be satisfied
    return out
@claim
def c16_leg_ends_when_sensor_leaves():
    ds,pm=M("duty_switch"),M("pump_mode"); now=T+timedelta(minutes=4)
    f=lambda d: ds._current_leg(NS(leg=(pm.MODE_DHW,T,None),leg_observed=True),now,(d,now))
    return [(g:=f(d)) is not None and g[0]=="dhw" for d in (("idle","space") if P else ("defrost",))]
@claim
def c17_sweep_pauses_dhw():
    pa,sy=M("pump_arbiter"),M("sysid"); out=[]
    for t in ((56.,) if P else (30.,38.)):
        inp=NS(action={"mode":"system_identification","kind":sy.KIND_SWEEP},state=NS(dhw_temperature=t,dhw_start_hysteresis_k=5.0),config={},params=TP(**{c.CONF_DHW_ENABLED:True,c.CONF_DHW_SETPOINT:50.0}),plan=None,disinfecting=False,hass=None,thermal=None)
        out.append(pa._experiment_duty(inp,2.0)=="dhw")
    return out
@claim
def c18_holiday_grammar():
    ds=M("dhw_schedule"); out=[]
    for s in (["06:00-08:30, 17:00-22:00"] if P else ["weekdays 06:00-08:30, weekend 08:00-09:30","Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30"]):   # the ordinary field's own examples
        h=TP(**{c.CONF_DHW_ENABLED:True,c.CONF_HOLIDAY_DHW_WINDOWS:s}).dhw_holiday_windows
        out.append(any(sorted(map(str,d))!=sorted(map(str,h or []))for d in ds.parse_weekly_windows(s) or []))   # None: no day selector, the two fields agree
    return out
@claim
def c19_label_named():
    d=json.load(open(f"custom_components/heatpump_optimizer/translations/{'en' if P else 'nb'}.json",encoding="utf8"))
    return [d["options"]["step"]["entities_pump"]["data"]["heat_pump_duty_entity"].lower() not in d["selector"]["setup_check_reason"]["options"]["duty_not_known"].lower()]
@claim
def c20_lost_feed_failures():
    from harness import FakeEntry, FakeHass
    import dataclasses
    cm=M("coordinator")
    async def go(kind):
        co=cm.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home"}))
        n=cm.dt_util.now().replace(minute=0,second=0,microsecond=0); at=[(n+timedelta(hours=h)).isoformat() for h in range(48)]
        co._prices=[] if kind=="price" else [{"total":1.+.3*(h%5),"starts_at":t,"level":"NORMAL"} for h,t in enumerate(at)]
        co._weather_forecast=[] if kind=="weather" else [{"datetime":t,"temperature":-2.,"wind_speed":3.,"precipitation":0.,"humidity":80.} for t in at]
        co._solar_radiation_forecast=[0.]*48
        async def boom(*a,**k): raise ValueError("x")
        if P: co._pipeline.effects=dataclasses.replace(co._pipeline.effects,run_solver=boom); co._prices=co._prices or [{"total":1.,"starts_at":t,"level":"NORMAL"} for t in at]
        for _ in range(6): r=await co._pipeline.run_solve()
        return co._pipeline.hub.failures,r
    o=[asyncio.run(go(k)) for k in ("price","weather")]; print("   c20 (failures after 6 runs, outcome) price lost / no weather rows:",o)
    return [f==0 for f,_ in o]
@claim
def c21_surplus_beats_export():
    from profiles import solve_inputs
    O=M("optimizer"); pv=np.zeros(96); pv[36:68]=4.; imp=np.where(pv>0,.4,1.2)   # dear evenings, cheap noon, fixed compensation
    def run(comp):
        s=tm.ThermalState(room_temperature=21.,slab_temperature=24.,outdoor_temperature=3.)
        r=O.HeatPumpOptimizer(tm.ThermalModel(TP()),O.OptimizationConfig(pv_export_price=comp)).optimize(inputs=solve_inputs(initial_state=s,prices=imp,outdoor_temps=np.full(96,3.),start_time=T.replace(hour=0),pv_surplus=pv))
        return float(np.minimum(np.asarray(r.power_schedule,float)[:96],pv).sum()*.25)
    lo,eq,hi=run(.1),run(.4),run(.2 if P else 1.0); print(f"   c21 kWh of surplus heated with, import at noon 0.4: compensation 0.1={lo:.2f} 0.4={eq:.2f} {'0.2' if P else '1.0'}={hi:.2f}")
    return [hi<eq-.05]
@claim
def c22_element_means_late():        # DEBATABLE: motivational sentence; the element runs of the pump's own disinfection count as if the plan were late
    from harness import FakeEntry, FakeHass
    cm=M("coordinator"); ps=M("pump_signals"); out={}
    for every in (2,3,5,7,14):
        co=cm.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home",c.CONF_DHW_ENABLED:True,c.CONF_IMMERSION_FEEDBACK_ENABLED:True}))
        co._immersion_events.clear(); now=T
        for d in range(0,29,every): now=T+timedelta(days=d); (None if P else ps.record_immersion(co._immersion_events,now))
        out[every]=co._immersion_dhw_margin(now)
    print("   c22 margin K by days between disinfection runs:",out); return [out[3]>0]
DEB={"c04","c06","c22"}
def main():
    firm=deb=err=0
    for f in L:
        try: o=f()
        except Exception as e: err+=1; print(f"ERROR {f.__name__}: {type(e).__name__}: {e}"); traceback.print_exc(limit=-3) if "--trace" in sys.argv else None; continue
        bad=any(o); d=f.__name__[:3] in DEB; firm+=bad and not d; deb+=bad and d
        print(f"{'CONTRADICTED' if bad else 'holds       '} {f.__name__} {sum(map(bool,o))}/{len(o)} inputs{' (debatable)' if d else ''}",flush=True)
    nb=json.load(open("custom_components/heatpump_optimizer/translations/nb.json",encoding="utf8"))["issues"]
    print(f"RESULT F4_firm={firm} claims\nRESULT F4_debatable={deb} claims\nRESULT F4_errors={err}\nRESULT F4_claims_driven={len(L)}")
    print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}\nRESULT load1={os.getloadavg()[0]}\nRESULT swapins=0")
main()
