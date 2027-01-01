#!/usr/bin/env python3
"""D1-s3 handlers_direct (D1.M5): inject a fault into each handler no test script or cycle reaches.

Metric: per injected site, escaped = the fault left the guarded function as an exception the
function does not declare; warns = WARNING+ records for ONE injection; result = what the caller got.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/handlers_direct.py
Handler reach is recorded by trace/sitecustomize.py (HANDLER_TRACE=<file>, trace/ on PYTHONPATH).
Perturbation: --healthy skips every injection: sites_faulted goes to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux cloud container, 4 cpu.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k,"1")
import asyncio, inspect, io, logging, pickle, subprocess, sys, types
from datetime import datetime, timedelta, timezone
from unittest import mock
sys.path[:0]=["tests","custom_components","tests/hastub"]
import numpy as np
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from homeassistant.exceptions import HomeAssistantError
import heatpump_optimizer as pkg
from heatpump_optimizer import (accuracy, arbiter_record, boost, climate, const, coordinator as cm, curve_learning, defrost, dhw_learning, dhw_schedule, diagnosis, disinfection, drift, driving_grade, fd_gradient, grid_fee, heat_curve, ledger, legionella, lockstep, off_restore, optimizer, price_model, process_worker, quiet_windows, room_source, scenario_offer, services, setpoint_check, slab_keep, store, store_schema, sysid, tank_memory, tariff, thermal_model, whatif, wood_fuel, circulation)
T0=datetime(2026,1,15,6,tzinfo=timezone.utc); dt_util.freeze(T0); HEALTHY="--healthy" in sys.argv
class Cap(logging.Handler):
    def __init__(s): super().__init__(); s.r=[]
    def emit(s,r): s.r.append((r.levelno,r.getMessage()[:120]))
cap=Cap(); lg=logging.getLogger(); lg.addHandler(cap); lg.setLevel(logging.DEBUG)
class Boom(RuntimeError): pass
def boom(*a,**k): raise Boom("injected")
async def aboom(*a,**k): raise Boom("injected")
class Bad:  # a member raising on any use
    def __getattr__(s,n): raise Boom("injected "+n)
async def solved():
    hass,entry,co=mk()
    async def ok(): pass
    co._fetch_tibber_prices=ok; co.data=await co._async_update_data(); return hass,entry,co
cases=[]
def case(name,declared=()):
    def deco(f): cases.append((name,declared,f)); return f
    return deco
def mk(**cfg):
    hass=FakeHass()
    for e,v in {"sensor.indoor":"21.0","sensor.outdoor":"-3.0","number.freq":"40","number.curve":"30","switch.x":"on","switch.p":"off"}.items(): hass.states.set(e,FakeState(v,last_updated=T0))
    base={const.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",const.CONF_DHW_TANK_VOLUME:180.0,**cfg}
    entry=FakeEntry(data=base); co=cm.HeatPumpOptimizerCoordinator(hass,entry); entry.runtime_data=co
    co._prices=[{"total":0.5+0.02*(h%24),"starts_at":(T0+timedelta(hours=h)).isoformat(),"level":"NORMAL"} for h in range(42)]
    return hass,entry,co
@case("_take_fresh_handover: stamp of the wrong type")
def _():
    hass=FakeHass(); pkg._plan_handovers(hass)["e"]={"x":1}; pkg._handover_stamps(hass)["e"]="x"; return pkg._take_fresh_handover(hass,"e",30.0)
@case("plan_promise: a None price")
def _(): return accuracy.plan_promise(T0,0.5,[21.0,21.0],[1.0],None,["x"])
@case("load_record: rows of the wrong shape")
async def _():
    class S:
        bounded=()
        async def async_load(s): return {"written":{"a":None,"b":5,"c":[1],"d":{}},"log":[None,5,{}],"dropped":5,"night_before":[1]}
    st=arbiter_record.ArbiterState(); await arbiter_record.load_record(st,S,FakeHass()); return st.written,st.log
@case("_due_inside_horizon: text")
def _(): return boost._due_inside_horizon(types.SimpleNamespace(data={"dhw_legionella_due_in_hours":"x","horizon_hours":24}))
@case("climate displace publish raises")
async def _():
    hass,entry,co=mk(); co.async_publish_current_action=aboom
    e=object.__new__(climate.HeatPumpOptimizerClimate); e.coordinator=co
    return await e._async_publish_displace_from_current_action("t")
def fake_worker(alive=True,closing=False,kill=False,wait=False):
    w=types.SimpleNamespace(); w.killed=0
    w.stdin=types.SimpleNamespace(close=boom if closing else lambda:None); w.poll=lambda:None if alive else 0
    def k(): 
        w.killed+=1
        if kill: raise Boom("kill")
    w.kill=k; w.terminate=lambda:None; w.wait=boom if wait else (lambda timeout=None:0)
    return w
@case("_shutdown_process_pool: close, wait and kill raise")
def _():
    out=[]
    for kw,ex in ((dict(closing=True,wait=True),False),(dict(closing=True,kill=True),True)):
        old=cm._PROCESS_WORKER; w=fake_worker(**kw); cm._PROCESS_WORKER=w
        try: cm._shutdown_process_pool(at_exit=ex); out.append((w.killed,cm._PROCESS_WORKER is None))
        finally: cm._PROCESS_WORKER=old
    return out
@case("_await_off_loop: timeout, twice",("ProcessWorkerTimeout",))
async def _():
    hass=FakeHass()
    async def t(*a): raise cm.ProcessWorkerTimeout("silent worker")
    with mock.patch.object(cm,"_await_process",t):
        try: await cm._await_off_loop(hass,len,[1])
        except cm.ProcessWorkerTimeout: pass
        await cm._await_off_loop(hass,len,[1])
@case("_await_off_loop: unavailable -> the executor answers")
async def _():
    async def t(*a): raise cm.ProcessWorkerUnavailable("gone")
    with mock.patch.object(cm,"_await_process",t): return await cm._await_off_loop(FakeHass(),len,[1])
@case("CoordinatorDiagnostics.of on a half-built coordinator / a raising summary")
def _():
    D=cm.CoordinatorDiagnostics; a=D.of(types.SimpleNamespace())
    n=next(iter(D.LEARNERS)); 
    with mock.patch.dict(D.LEARNERS,{n:lambda c:boom},clear=False): b=D.of(types.SimpleNamespace())
    return a.cop_scale,b.learner_summaries
@case("_thermal_param_changes: bad windows")
def _():
    f=cm._thermal_param_changes; n=len(inspect.signature(f).parameters)
    hass,entry,co=mk(); return f({"dhw_windows":"25:99-xx"}) if n==1 else f(co,{"dhw_windows":"25:99-xx"})
@case("ecl110 subscription refused")
async def _():
    hass,entry,co=mk(ecl110_state_topic="a/b"); 
    with mock.patch.object(cm.mqtt,"async_subscribe",aboom,create=True): await co._async_setup_ecl110_state_subscription()
    return co._unsub_ecl110_state
@case("first refresh light: input read raises",("UpdateFailed",))
async def _():
    hass,entry,co=mk(); co._async_read_inputs=aboom; await co._async_first_refresh_light()
@case("first refresh light: UpdateFailed passes",("UpdateFailed",))
async def _():
    hass,entry,co=mk()
    async def u(): raise cm.UpdateFailed("x")
    co._async_read_inputs=u; await co._async_first_refresh_light()
@case("weather fetch raises with an unreadable current state")
async def _():
    hass,entry,co=mk(weather_entity="weather.h"); hass.states.set("weather.h",FakeState("x",attributes={"temperature":1.0},last_updated=T0)); hass.services.async_call=aboom
    def bad(s): raise ValueError("x")
    with mock.patch.object(cm,"_fabricated_forecast",bad): await co._fetch_weather_forecast(); await co._fetch_weather_forecast()
    return co._weather_forecast,co.weather_stale_hours()
@case("_solar_location malformed, twice")
def _():
    hass,entry,co=mk(solar_location={"latitude":"x","longitude":[]}); hass.config.latitude,hass.config.longitude=59.0,18.0
    co._solar_location(); return co._solar_location()
@case("manual plan store unreadable / unreadable record")
async def _():
    hass,entry,co=mk(); co._manual_plan_store=types.SimpleNamespace(async_load=aboom); await co._async_load_manual_plan(); saved=[]
    for bad in ("x",[1],{"created_at":5},{"space":5,"created_at":"x"},{"space":[{"start":"x"}]}):
        async def l(b=bad): return b
        async def s(d): saved.append(d)
        co._manual_plan_store=types.SimpleNamespace(async_load=l,async_save=s); await co._async_load_manual_plan()
    return co._manual_override,saved
@case("manual plan record unreadable AND the store refuses the reset")
async def _():
    hass,entry,co=mk()
    async def l(): return "x"
    co._manual_plan_store=types.SimpleNamespace(async_load=l,async_save=aboom); await co._async_load_manual_plan()
@case("_entity_state: attributes no mapping")
def _():
    hass,entry,co=mk(); hass.states.set("sensor.z",types.SimpleNamespace(state="1",attributes=5)); return co._entity_state("sensor.z")
@case("_capture_diagnosis_inputs: weather, then state raise")
def _():
    hass,entry,co=mk(); co._current_weather=boom; a=co._capture_diagnosis_inputs(); 
    with mock.patch.object(cm,"replace",boom): b=co._capture_diagnosis_inputs()
    return a["planned"]["wind_speed"],b
@case("frequency write fails, three times")
async def _():
    hass,entry,co=mk(compressor_freq_entity="number.freq"); hass.services.async_call=aboom; out=[]; seen=[]
    real=hass.services.async_call
    async def call(*a,**k): seen.append(a[:2]); raise Boom("injected")
    hass.services.async_call=call
    co._freq_mode=lambda:cm.FREQ_MODE_CONTROL; co._learned.freq_map.recommend=lambda *a:55.0; co._freq_entity_reading=lambda:(40.0,20.0,90.0,"x"); co._commanded_split=lambda:None
    with mock.patch.object(cm,"_plan_let_go",lambda c:False), mock.patch.object(cm.pump_arbiter,"served_kw",lambda *a:3.0):
        for _ in range(3): co._freq_last_write=None; out.append(await co._command_frequency())
    return out,len(seen)
@case("async_simulate: refused windows, then the solve raises, then the tile raises")
async def _():
    hass,entry,co=await solved(); a=await co.async_simulate({"dhw_windows":"25:99-xx"},limited=False)
    with mock.patch.object(cm,"_await_optimize",aboom): b=await co.async_simulate({"comfort_temp_day":20.0},limited=False)
    c=await co.async_simulate({"comfort_temp_day":20.0},limited=False)
    return a.get("error"),b,"cost_delta" in c
@case("steady_pair: the solve raises")
async def _(): return await whatif.steady_pair(whatif.WhatIfState(),1,lambda o:(1,2),aboom,{"a":1},None)
@case("scratch_copies: refused",("Refused",))
def _(): whatif.scratch_copies(types.SimpleNamespace(),types.SimpleNamespace(),{"dhw_windows":"zz"})
@case("defrost: elapsed on a text stamp, grid junk")
def _():
    w=object.__new__(defrost.DefrostWindow); f=vars(defrost.DefrostWindow)["_elapsed"]; f=getattr(f,"__func__",f); n=len(inspect.signature(f).parameters)
    return [f(*((w,)*(n-2)),types.SimpleNamespace(tzinfo=None),types.SimpleNamespace(tzinfo=None)),defrost.DefrostDerate.from_dict({k:[["x",10**400]] for k in ("grid","counts","values","samples","derate","buckets")}) is not None]
@case("diagnosis: baseline, swap and record raise; realised text")
def _():
    p=thermal_model.ThermalParameters(); m=thermal_model.ThermalModel(p); s=thermal_model.ThermalState()
    pl={"electrical_power":1.0,"outdoor_temp":0.0,"wind_speed":0.0,"solar_radiation":0.0,"external_heat_kw":0.0,"humidity":80.0,"hour_of_day":1.0,"dt_hours":0.5}
    k=diagnosis.SWAPPABLE; a=diagnosis.attribute(m,s,{},{},21.0); b=diagnosis.attribute(m,s,pl,{k[0]:"x"},21.0)
    real=diagnosis._room_after; n=[0]
    def once(*x):
        n[0]+=1
        if n[0]>1: raise Boom("swap")
        return real(*x)
    with mock.patch.object(diagnosis,"_room_after",once): c=diagnosis.attribute(m,s,pl,{k[0]:9.0,k[1]:9.0},21.0)
    return a,b and b["contributions"],c and c["contributions"],diagnosis.diagnose_record({"x":1},p)
@case("drift: cusum text, singular matrix, year-1 stamps")
def _():
    c=drift.Cusum(1.0,0.1); c.load({"stat":"x"}); nv=T0.replace(tzinfo=None); e=timezone(timedelta(hours=14))
    return c.stat,drift._positive_definite([0.0]*4,2),drift.comparable_ts("0001-01-01T00:00:00",T0,naive_zone=e),drift.comparable_ts("9999-12-31T23:59:59+00:00",nv,local_fn=lambda t:t.astimezone(e))
@case("fd_gradient: no /proc, no dyld, refused libraries")
def _():
    a=fd_gradient._darwin_loaded_libraries()
    def no(*x,**k): raise OSError("no proc")
    with mock.patch.object(fd_gradient,"open",no,create=True): b=fd_gradient._linux_loaded_libraries()
    c=fd_gradient._bind_handle("/nonexistent/libopenblas.so"); saved=os.RTLD_NOLOAD; del os.RTLD_NOLOAD
    try: d=fd_gradient._bind_handle("/nonexistent/x.so")
    finally: os.RTLD_NOLOAD=saved
    return a,b,c,d
@case("peak_window_shown text")
def _(): return grid_fee.peak_window_shown({const.CONF_PEAK_TARIFF_WINDOW:"x"})
@case("roll_receipts: a month that will not freeze, two rolls")
def _():
    L=types.SimpleNamespace(months={"2025-11":{},"2025-12":{}}); r,x=ledger.roll_receipts(L,{},"2026-01",boom); r2,y=ledger.roll_receipts(L,r,"2026-01",boom); return sorted(r2),x,y
@case("legionella store raises")
async def _():
    hass,entry,co=mk(); g=next(v for v in vars(co).values() if isinstance(v,legionella.LegionellaGuard)); 
    class St:
        async_load=aboom; async_save=aboom
    g.store=St(); g.last_cycle=None; await g.async_load(); return g.counted_from
@case("lockstep ranked_starts: a start whose objective raises")
def _():
    def b(*a): raise ValueError("batch")
    def f(x):
        if x[0]>0: raise ArithmeticError("x")
        return 1.0
    return len(lockstep.ranked_starts(f,[np.zeros(2),np.ones(2)],b))
@case("process_worker: unprintable, unpicklable, unloadable, raising jobs")
def _():
    class U:
        def __str__(s): raise Boom("str")
    out=[process_worker._describe(U())]; b=io.BytesIO(); process_worker._dump(b,("ok",lambda:0)); out.append(len(b.getvalue())>0)
    for job in (pickle.dumps((int,("x",))),b"garbage",pickle.dumps((len,([],)))):
        o=io.BytesIO(); fake=types.SimpleNamespace(stdin=types.SimpleNamespace(buffer=io.BytesIO(job)),stdout=types.SimpleNamespace(buffer=o),path=sys.path)
        with mock.patch.object(process_worker,"_bootstrap",lambda:None), mock.patch.object(process_worker,"sys",fake): process_worker.run_worker()
        out.append(len(o.getvalue())>0)
    return out
@case("process_worker bootstrap: an unresolvable sys.path entry")
def _():
    with mock.patch.object(sys,"path",list(sys.path)+["loopdir"]):
        real=process_worker.Path.resolve
        def r(s,*a,**k):
            if s.name=="loopdir": raise OSError("loop")
            return real(s,*a,**k)
        with mock.patch.object(process_worker.Path,"resolve",r): n=len(inspect.signature(process_worker._bootstrap).parameters); process_worker._bootstrap(*([str(process_worker.__file__)]*n)); return "loopdir" in sys.path
@case("windows: quiet overlap, hot-water week, in force, tariff masks, bad rules")
def _():
    q=[quiet_windows.overlap_problem("22:00-06:00","","zz"),quiet_windows._hot_water_week({"dhw_windows":"zz"})]
    tariff.peak_tariff_months("foo"); tariff.peak_tariff_hours("bar"); q.append(dhw_schedule._parse_day_selector("mo-mo-")); q.append(dhw_schedule._parse_day_selector("mo-we"))
    with mock.patch.object(dhw_schedule,"_DAY_TOKENS",("zz",)): q.append(dhw_schedule._parse_day_selector("mo-we"))
    q.append(len(dhw_schedule.windows_in_force(thermal_model.ThermalParameters(),types.SimpleNamespace(predictive_info={"dhw_windows":"zz"}),T0)))
    q.append(grid_fee.GridFeeSchedule.from_config({"grid_fee_mode":"rules","grid_fee_rules":"junk"}).rules); return q
@case("room_source.states_for: unhashable/unweakable owner")
def _(): return room_source.states_for(5)
@case("scenario _finite_field text")
def _(): e={}; return scenario_offer._finite_field(e,{"a":"x"},"a"),e
@case("services._english unknown key, missing placeholder")
def _(): return services._english("no_such_key",{}),services._english(next(k for k,v in services._ENGLISH_EXCEPTIONS.items() if "{" in v["message"]),{})
@case("setpoint_check raises")
def _(): 
    with mock.patch.object(setpoint_check,"_evaluate",boom): return setpoint_check.evaluate(None)
@case("slab/tank stores raise")
async def _():
    hass=FakeHass(); st=lambda:types.SimpleNamespace(async_load=aboom,bounded=()); k=slab_keep.SlabKeep(hass,"e"); k.store=st; t=object.__new__(tank_memory.TankMemory); object.__setattr__(t,"store",st)
    return await k.async_first_seed(T0,thermal_model.ThermalState(),thermal_model.ThermalParameters()),await t.async_restore()
@case("store_schema: text key, bad date")
def _(): return store_schema.in_domain(store_schema.Domain("int"),"x",key=True),store_schema.in_domain(store_schema.Domain("instant"),"2026-99-99T00:00:00"),store_schema.in_domain(store_schema.Domain("real"),"inf",key=True)
@case("sysid _lm_solve: singular normal matrix")
def _(): 
    with mock.patch.object(np.linalg,"solve",side_effect=np.linalg.LinAlgError("s")): return sysid._lm_solve(lambda x:np.asarray(x)-1.0,np.zeros(2),3)
@case("thermal: clamp on text, gains profile junk, non-finite seam")
def _():
    import inspect as I; src=I.getsource(thermal_model.ThermalParameters.clamp); p=thermal_model.ThermalParameters()
    for n in list(vars(p)):
        if isinstance(vars(p)[n],float):
            q=thermal_model.ThermalParameters(); setattr(q,n,"x")
            try: q.clamp()
            except (TypeError,ValueError): pass
    q=thermal_model.ThermalParameters(); q.internal_gains_profile=["x"]*24; hass,entry,co=mk(); L=co._learned; out=[]
    for n,f in vars(type(L)).items():
        if hasattr(f,"__wrapped__"): getattr(L,n)("x"); getattr(L,n)(10**400); out.append(n)
    return thermal_model.ThermalModel(q).internal_gains_at(3.0),out
@case("track_comfort: the floor port raises")
def _():
    from heatpump_optimizer import thermal_learning as tl
    hass,entry,co=mk(); L=co._learned; real=L._ports
    class P:
        def __getattr__(s,n): return boom if n=="comfort_floor_c" else (lambda *a,**k:None) if n=="frozen" else getattr(real,n)
        def config(s): return types.SimpleNamespace(curve_learning_enabled=True)
    L._ports=P()
    with mock.patch.object(tl.heat_curve,"commanded",lambda c:True), mock.patch.object(tl,"learner_room_unread",lambda *a:None): return L.track_comfort(T0)
@case("wood fuel: overflow and mixed stamps, view without a price")
def _():
    nv=T0.replace(tzinfo=None); e=timezone(timedelta(hours=14))
    a=wood_fuel._slot_liters_and_hours({"liters":5,"start":"0001-01-01T00:00:00+14:00","end":"9999-12-31T23:59:59-12:00"},[T0]); 
    with mock.patch.object(wood_fuel,"utc_elapsed_seconds",side_effect=TypeError("mixed")): b=wood_fuel.detected_wood_slots([T0,nv],[1.0,0.0])
    with mock.patch.object(wood_fuel,"_sane_fuel",lambda *x:(1,2,3,4)), mock.patch.object(wood_fuel,"wood_sek_per_kwh",side_effect=KeyError("x")): c=wood_fuel.build_wood_fuel_view({},prices=[1.0],cops=[3.0],runs=[True],timestamps=[T0],forecast_kw=[0.0])
    return a,len(b),c
@case("price rows junk")
def _():
    return price_model.apply_price_adjustments([{"total":"x"},{"total":10**400}],1.0,0.0),price_model._entries_by_day([{"starts_at":"x","total":1},{"starts_at":T0.isoformat(),"total":"x"}])
@case("disinfection write fails, three times")
async def _():
    hass,entry,co=mk(); d=disinfection.DisinfectionSwitch({"dhw_disinfection_switch_entity":"switch.x"},aboom,lambda e:hass.states.get(e))
    d._flag_now=lambda e:False
    return [await d._write("switch.x","turn_on") for _ in range(3)],d.failed
@case("heat curve send fails, three times")
async def _():
    hass,entry,co=mk(); hass.services.async_call=aboom; return [await heat_curve._send(hass,entry,"number.curve",3.0) for _ in range(3)]
@case("optimizer: a duty candidate raises, restart and status raise")
def _():
    out=[]
    with mock.patch.object(optimizer,"_lbfgsb_run",boom): 
        best=types.SimpleNamespace(x=np.zeros(2),fun=1.0); sg=inspect.signature(optimizer._lbfgsb_restart); kw={k:None for k in sg.parameters}; kw.update(best=best) if "best" in kw else None
        try: out.append(optimizer._lbfgsb_restart(**kw) is best)
        except TypeError as e: out.append(str(e))
    out.append(optimizer._solver_status(types.SimpleNamespace(x=np.zeros(1),success=False,status=2,message="m",fun=1.0),boom,np.zeros(1)))
    return out
@case("off_restore: writer, release and stop hooks raise or hang; store remove raises")
async def _():
    hass,entry,co=mk(); out=[]; O=off_restore
    h=O._Held(None,loaded=True)
    out.append(await O._land(hass,entry,h,"k",None,"number.curve",1.0,"off",aboom,True)); out.append(await O._land(hass,entry,h,"k",None,"number.curve",1.0,"off",aboom,True))
    h.armed["r"]=1.0
    with mock.patch.dict(O._RELEASES,{"r":aboom}): out.append(await O._restore_key(hass,entry,{},h,"r","off")); out.append("r" in h.armed)
    ran=[]
    async def good(*a): ran.append(1)
    loop=asyncio.get_running_loop()
    with mock.patch.dict(O._BEFORE_STOP,{"a":aboom,"b":good},clear=True): await O._run_before_stop(hass,entry,{},h,loop.time()+5)
    async def hang(*a,**k): await asyncio.sleep(60)
    with mock.patch.dict(O._BEFORE_STOP,{"a":hang},clear=True): await O._run_before_stop(hass,entry,{},h,loop.time()+0.05)
    out+=[ran,sorted(h.stopping)]
    class S:
        async def async_load(s): return {}
        async_remove=aboom; bounded=()
    with mock.patch.object(O,"_store",lambda *a:S()): out.append(await O.async_forget(hass,"e"))
    with mock.patch.object(O,"STOP_WAIT_S",0.05), mock.patch.object(O,"async_restore",hang), mock.patch.object(O,"_holds",lambda k:True), mock.patch.dict(O._STOP_RESTORES,{"r":True}), mock.patch.dict(O._BEFORE_STOP,{},clear=True):
        rec=await O._armed_record(hass,entry); rec.armed["r"]=1.0; t=loop.time(); await O.async_let_go(hass,entry,{},"stop"); out.append(round(loop.time()-t,1)<1)
    return out
@case("store: a version nobody migrates, a cancelled read")
async def _():
    out=[]
    for err in (NotImplementedError,asyncio.CancelledError):
        s=store.QuarantiningStore(FakeHass(),1,"k"+err.__name__)
        async def r(e=err): raise e()
        s._async_read=r
        try: await s.async_load()
        except BaseException as e: out.append((type(e).__name__,s._store_key in store._UNREAD))
    return out
@case("dhw learners: stores and rates")
async def _():
    hass,entry,co=mk(); L=next(v for v in list(vars(co).values())+list(vars(co._learned).values()) if isinstance(v,dhw_learning.DhwProfileLearner)); out=[]
    L.profile_store=types.SimpleNamespace(async_load=aboom); out.append(await L.async_load_profile())
    L._restore_daytypes({"weekday_samples":"x","weekend_samples":"x","weekday":[1/24]*24,"weekend":[1/24]*24,"profile_weekday":[1/24]*24,"profile_weekday_samples":"x"},reset_missing=True); 
    for rate in ("x",None,[1]):
        try: L.standby.load({"cooling_rate":rate,"cooling_samples":"x"})
        except TypeError as e: out.append("sig "+str(e))
        try: L.apply_payload({"cooling_rate":rate,"standby":rate})
        except KeyError as e: out.append("key "+str(e))
    return out
@case("a before-stop hook raising its OWN TimeoutError with time left: do the others run?")
async def _():
    hass,entry,co=mk(); O=off_restore; h=O._Held(None,loaded=True); ran=[]
    async def own(*a): raise TimeoutError("the hook's own wait")
    async def other(*a): ran.append("other")
    loop=asyncio.get_running_loop(); real=list(O._BEFORE_STOP)
    with mock.patch.dict(O._BEFORE_STOP,{"a":own,"b":other},clear=True): await O._run_before_stop(hass,entry,{},h,loop.time()+30)
    return "registered:",{k:f"{v.__module__.split('.')[-1]}.{v.__qualname__}" for k,v in O._BEFORE_STOP.items()},"later hooks run:",ran
@case("price tile: the what-if raises")
async def _():
    hass,entry,co=mk(); out=[cm._plausible_forecast_rows([{"temperature":"abc"}])]; co.async_simulate=aboom
    import heatpump_optimizer.price_tiles as pt
    turn=types.SimpleNamespace(pinned=lambda k:("n",{}),pin=lambda k,f:None,owed=True)
    fake=types.SimpleNamespace(_config=types.SimpleNamespace(price_tiles_enabled=True)); real=co._ctx; co._ctx=fake
    try:
        with mock.patch.object(pt,"begin",lambda *a:turn), mock.patch.object(pt,"specs",lambda *a:{}): await cm.HeatPumpOptimizerCoordinator._maybe_refresh_price_tile(co,types.SimpleNamespace(config=None,params=types.SimpleNamespace(max_electrical_power=1.0)))
    finally: co._ctx=real
    return out
@case("accuracy: the COP tag raises over two cycles")
async def _():
    hass,entry,co=await solved(); co._learned.measured_cop.residual=boom
    for c in (1,2):
        now=T0+timedelta(minutes=30*c); dt_util.freeze(now)
        for e,v in {"sensor.indoor":"21.0","sensor.outdoor":"-3.0"}.items(): hass.states.set(e,FakeState(v,last_updated=now))
        co.data=await co._async_update_data()
    dt_util.freeze(T0); return co.last_update_success if hasattr(co,"last_update_success") else None
@case("optimizer: the priced-switch candidate raises inside a real solve")
async def _():
    from heatpump_optimizer import duty_legs
    hits=[]
    def bad(*a,**k): hits.append(1); raise Boom("ban")
    with mock.patch.object(duty_legs,"switch_ban",bad), mock.patch.object(duty_legs,"switch_weight",lambda *a,**k:1.0), mock.patch.object(optimizer,"_priced_stops",lambda o:[1.0]):
        o=types.SimpleNamespace(config=types.SimpleNamespace(start_price=1.0),_space_avail="A",_dhw_requirement="R")
        with mock.patch.object(optimizer,"_duty_floor",lambda o:0.0), mock.patch.object(optimizer,"_walk_inputs",lambda *a:(1,2,3)), mock.patch.object(optimizer,"_leg_rule",lambda o:None):
            inc=("s","d","optimal"); r=optimizer._avoid_priced_switches(o,None,None,None,None,1.0,inc)
    return r is inc,len(hits),o._space_avail,o._dhw_requirement
@case("services: assign_entity onto another entry's identity",("ServiceValidationError",))
async def _():
    hass,entry,co=mk(); hass.config_entries.entries.append(entry)
    def dup(*a,**k): raise services.AbortFlow("already_configured")
    opts=[o for o in vars(const).values() if o=="heat_pump_power_entity"]
    with mock.patch.object(services,"identity_update",dup): 
        await services.handle_assign_entity(hass,types.SimpleNamespace(data={"key":"heat_pump_power_entity","slot":"heat_pump_power_entity","entity_id":"sensor.indoor"},context=None))
@case("sysid: both least-squares fits refuse")
def _():
    out=[]; rng=np.random.default_rng(1)
    for n in (0,1):
        s=sysid.SystemIdentification(); sm=[sysid.SysIdSample(T0+timedelta(minutes=10*i),20+0.05*i+rng.normal()*.01,-3.0,2.0 if i%6>2 else 0.0,("settle","step","relax")[min(2,i//6)],True) for i in range(18)]
        s._usable_samples=lambda sm=sm:sm; real=np.linalg.lstsq; k=[0]
        def ls(*a,**kw):
            k[0]+=1
            if k[0]>n: raise np.linalg.LinAlgError("svd")
            return real(*a,**kw)
        with mock.patch.object(np.linalg,"lstsq",ls), mock.patch.object(np.linalg,"solve",side_effect=np.linalg.LinAlgError("s")): r=s.identify(); out.append((r.completed,r.reason))
    return out
@case("wood slot whose span overflows; draw-range sample junk")
def _():
    from heatpump_optimizer import draw_range as R
    with mock.patch.object(wood_fuel,"utc_elapsed_seconds",side_effect=OverflowError("x")): a=wood_fuel._slot_liters_and_hours({"liters":5,"start":T0.isoformat(),"end":(T0+timedelta(hours=1)).isoformat()},[T0])
    r=R.DrawRange.from_dict({"config":[1.0,5.0],"samples":[["x","y"],5,None,[2.0,3.0]]}); return a,len(r.samples)
@case("dhw planner: a stored window energy of the wrong shape")
def _():
    from heatpump_optimizer import dhw_planner as N
    p=thermal_model.ThermalParameters(); w=[(6.0,9.0)]
    class Junk(dict):
        def get(s,k,d=None): return ("x",)
        def __bool__(s): return True
    p.dhw_window_ready_energy=Junk(); o=object.__new__(N.DhwPlanner); 
    m=thermal_model.ThermalModel(p); 
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    try: pl=N.DhwPlanner(m)
    except TypeError: pl=N.DhwPlanner(*[m]*len([q for q in inspect.signature(N.DhwPlanner).parameters.values() if q.default is q.empty]))
    return len(pl._dhw_window_floors(p,w,np.arange(48)*0.5%24,None,0.5,48,None))
@case("store import on the declared floor")
def _():
    code="import sys;sys.path[:0]=['tests','custom_components','tests/hastub'];import homeassistant.helpers.storage, homeassistant.exceptions as e\ndel e.UnsupportedStorageVersionError\nfrom heatpump_optimizer import store;print(store._DOWNGRADE)"
    return subprocess.run([sys.executable,"-c",code],capture_output=True,text=True,timeout=60).stdout.strip()
@case("draw map, driving book, room history column")
def _():
    from heatpump_optimizer import draw_range as R, room_history as Q
    m=R._stored_map({"map_rows":{n:"x,1" for n in R.MAP_COLUMNS}},1e18); r=R.DrawRange.from_dict({"samples":[["x","y"],5,None],"engaged":[["x"],[None,1,2,3]],"idle":[1]})
    b=driving_grade.stored_book({"day":"2026-01-15","kwh":"x","sek":{},"spot_sum":[],"hours":"y","spot":"x","price_h":None},lambda d:True); n=next(iter(Q._RANGES)); return len(getattr(m,"rows",())),b is not None,Q._unpack("x,1",n,2)
async def main():
    tot=esc=noisy=0
    for name,declared,f in cases:
        cap.r.clear(); tot+=1
        if HEALTHY: continue
        try:
            r=f(); r=await r if inspect.isawaitable(r) else r; st="ok"
        except BaseException as e:
            r=f"{type(e).__name__}: {e}"[:150]; st="declared" if type(e).__name__ in declared or any(b.__name__ in declared for b in type(e).__mro__) else "ESCAPED"; esc+=st=="ESCAPED"
        w=[m for l,m in cap.r if l>=30]; 
        print(f"{st:9}{name} | warns={len(w)} {w[:2]} | {str(r)[:210]}")
    print(f"RESULT sites_faulted={0 if HEALTHY else tot}"); print(f"RESULT escaped={esc}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    import time as _t, resource as _r
    print(f"RESULT thread_factor={_t.process_time()/max(_t.thread_time(),1e-9):.3f}"); print(f"RESULT swapins={_r.getrusage(_r.RUSAGE_SELF).ru_nswap}")
asyncio.run(main())
