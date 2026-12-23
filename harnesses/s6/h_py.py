"""D6-s6-14: each Python literal's emitting path executed and the captured log/placeholder read.
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 h_py.py"""
import asyncio, logging, inspect, json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np, profiles as PR
from harness import FakeEntry, FakeHass, FakeState
from plants import _LC_DATA
from homeassistant.util import dt
from heatpump_optimizer import coordinator as CO, config_flow as CF, const as K, dhw_planner as DP, optimizer as O, thermal_model as TM, off_restore, circulation, entry_config
logs=[]
class H(logging.Handler):
    def emit(self,r): logs.append(r.getMessage())
lg=logging.getLogger("heatpump_optimizer"); lg.addHandler(H()); lg.setLevel(logging.DEBUG); lg.propagate=False
def block(name):
    def deco(f):
        logs.clear()
        try: print(f"RESULT {name}:", f())
        except Exception as e: print(f"RESULT {name}: ERR {type(e).__name__} {e}")
        return f
    return deco
def grab(s): return [l[:170] for l in logs if s in l][:2]
def coord(data, states=None, eid="test_entry"):
    return CO.HeatPumpOptimizerCoordinator(FakeHass(states or {}),FakeEntry(data=data,entry_id=eid))
@block("worker_alive_rc_none")
def _():
    class W:
        stdin=NS(write=lambda b:None,flush=lambda:None); stdout=None; killed=False
        def poll(s): return 1 if s.killed else None
        def kill(s): s.killed=True
        def wait(s,timeout=None): return 0
    w=W(); w.stdout=__import__("io").BytesIO(b"not a pickle")
    real=CO._ensure_worker; CO._ensure_worker=lambda:w
    try: CO._run_in_process(len,([1],)); return "no error"
    except CO.ProcessWorkerUnavailable as e: return f"{e} ; worker then killed={w.killed}"
    finally: CO._ensure_worker=real
def failing_process():
    async def boom(*a,**k): raise CO.ProcessWorkerUnavailable("x")
    CO._await_process=boom
@block("worker_fallback_counts_calls_and_cap")
def _():
    failing_process()
    h=FakeHass({}); done=[]
    async def ex(f,*a): done.append(1); return "plan"
    h.async_add_executor_job=ex; CO._CURRENT_ENTRY_ID.set("e1")
    out=[]
    async def go():
        for i in range(4):
            logs.clear(); before=len(done)
            try: await CO._await_optimize(h,None,None); r="ok"
            except Exception as err: r=type(err).__name__+": "+str(err)[:110]
            out.append((i+1,r,"in_process_ran" if len(done)>before else "NOT_run",bool(grab("solving in this process instead"))))
    asyncio.run(go())
    return f"calls(n, result, solve, 'solving in this process' logged)={out}; no cycle counter involved: what-if path uses same _await_optimize={'_await_optimize(self.hass, scratch' in inspect.getsource(CO)}"
@block("tibber_recovered_on_entity")
def _():
    now=datetime.now(timezone.utc); hour=now.replace(minute=0,second=0,microsecond=0)
    c=coord({**_LC_DATA,"price_source":"entity","price_entity":"sensor.pr"},{})
    async def go():
        try: await c._fetch_tibber_prices()
        except Exception: pass
        c.hass.states.set("sensor.pr",FakeState("1",last_updated=now,attributes={"raw_today":[{"start":(hour+timedelta(hours=i)).isoformat(),"value":1.0} for i in range(-2,30)]}))
        await c._fetch_tibber_prices()
    names=[n for n in dir(c) if "price" in n.lower() and "fetch" in n.lower()]
    if not hasattr(c,"_fetch_tibber_prices"): return f"fetch methods {names}"
    asyncio.run(go()); return f"entity install log: {grab('recovered')}"
@block("weather_no_last_forecast")
def _():
    c=coord({**_LC_DATA,"weather_entity":"weather.gone"})
    asyncio.run(c._fetch_weather_forecast())
    return f"forecast_len_before_and_after={len(c._weather_forecast or [])} log={grab('last forecast')}"
@block("weather_one_row")
def _():
    now=dt.now()
    c=coord({**_LC_DATA,"weather_entity":"weather.w"},{"weather.w":FakeState("sunny")})
    async def call(*a,**k): return {"weather.w":{"forecast":[{"datetime":now.isoformat(),"temperature":1.0}]}}
    c.hass.services.async_call=call
    asyncio.run(c._fetch_weather_forecast())
    return f"log={grab('weather forecast entries')} outage={c._weather_outage_cycles}"
@block("immersion_release_over_nameplate")
def _():
    from heatpump_optimizer import thermal_model
    c=coord({**_LC_DATA,"heat_pump_power_entity":"sensor.p"})
    nm=c._thermal_params.max_electrical_power
    src=inspect.getsource(thermal_model.immersion_over) if hasattr(thermal_model,"immersion_over") else ""
    res=(CO.immersion_over(nm*1.10,c._thermal_params,nm), CO.immersion_over(nm*1.4,c._thermal_params,nm), CO.immersion_over(nm*1.4,c._thermal_params,0.0))
    return f"nameplate={nm}: immersion_over(1.10x, commanded nameplate)={res[0]} (1.4x)={res[1]} (1.4x, no heat commanded)={res[2]}"
@block("skip_reason_no_baseline")
def _():
    s=inspect.getsource(CO); i=s.index('"no room reading" if interval else')
    g=inspect.getsource(CO.HeatPumpOptimizerCoordinator)
    j=g.index("def _house_interval") if "def _house_interval" in g else -1
    import re
    fn=re.findall(r"interval = (?:self\.)?(\w+)\(",s)
    c=coord({**_LC_DATA})
    name=next((n for n in fn if hasattr(c,n)),None)
    val=getattr(c,name)() if name else "?"
    return f"interval builder={name} on first cycle (power readable, no hot water) returns {val!r}"
@block("stale_plan_consumers")
def _():
    c=coord({**_LC_DATA,"heat_curve_displace_entity":"number.d","ecl110_displace_set_topic":"t/x"})
    import heatpump_optimizer.heat_curve as hc
    lines=[l.strip() for l in inspect.getsource(hc).splitlines() if "off_restore.register" in l or "stale=" in l or "cooling=True" in l]
    return str(lines[:6])
@block("off_restore_pump_unreadable")
def _():
    h=FakeHass({"switch.pump":FakeState("unavailable")}); calls=[]
    async def on(call): calls.append("turn_on")
    async def off(call): calls.append("turn_off")
    h.services.async_register("switch","turn_on",on); h.services.async_register("switch","turn_off",off)
    r=off_restore.Restorer
    src=inspect.getsource(circulation._register)
    src2=inspect.getsource(off_restore)
    i=src2.index("unread_value if")if "unread_value if" in src2 else src2.index("restorer.unread_value")
    return "circulation registers: "+" ".join(src.split())[-170:]+" | restore uses: "+src2[i-120:i+120].replace("\n"," ")
@block("buffer_cap_count")
def _():
    s=inspect.getsource(O); i=s.index('"Buffer cap tightened'); seg=s[i-700:i+200]
    return f"changed only if new_cap<cap: {'if new_cap < float(power_caps[i]) - 1e-9' in seg}; printed count is count_nonzero(refused>1e-9): {'int(np.count_nonzero(refused > 1e-9))' in seg}"
@block("dhw_lp_second_pass")
def _():
    real=DP.linprog; out=[]
    for mode in ("raise","fail"):
        for failing_call in (1,2):
            n=[0]
            def lp(*a,**k):
                n[0]+=1
                if n[0]==failing_call:
                    if mode=="raise": raise RuntimeError("boom")
                    return NS(success=False,message="nope")
                return real(*a,**k)
            DP.linprog=lp; logs.clear()
            m=96; st=datetime(2026,1,14); prices=np.asarray(PR.prices("winter_typical",st))[:m]
            opt=O.HeatPumpOptimizer(TM.ThermalModel(TM.ThermalParameters.from_config(PR.house())),O.OptimizationConfig())
            opt.optimize(inputs=PR.solve_inputs(initial_state=TM.ThermalState(room_temperature=21.0,dhw_temperature=47.0),prices=prices,outdoor_temps=np.full(m,-5.0),start_time=st))
            out.append((mode,f"call{failing_call}",n[0],grab("greedy")[:1]))
    DP.linprog=real
    s=inspect.getsource(DP); i=s.index('"DHW cost LP raised')
    return f"{out}; 'best' initial None: {'best = None' in s[i-6000:i]}"
@block("factory_kept_reasons")
def _():
    import heatpump_optimizer.__init__ as _i, pathlib
    uses=[p.name for p in pathlib.Path("custom_components/heatpump_optimizer").glob("*.py") if "FACTORY_KEPT[" in p.read_text() or "FACTORY_KEPT.values" in p.read_text() or "FACTORY_KEPT.items" in p.read_text()]
    a,b=entry_config.factory_settings({"main_fuse_a":0,"radiation_sensor_entity":"x"},{},two_zone=False,dhw=True,wood=False)
    s=inspect.getsource(CO); 
    return f"reason strings read by {uses or 'nothing'}; DEFAULT_MAIN_FUSE_A={K.DEFAULT_MAIN_FUSE_A}; radiation read gated on source={'solar_forecast_source' in s[s.index('CONF_SOLAR_RADIATION')-200:s.index('CONF_SOLAR_RADIATION')+200] if 'CONF_SOLAR_RADIATION' in s else 'n/a'}; default source={K.DEFAULT_SOLAR_FORECAST_SOURCE}"
def page(data, step, lang):
    h=FakeHass({}); h.config.language=lang; e=FakeEntry(data=data); h.config_entries.entries.append(e)
    async def go():
        f=CF.HeatPumpOptimizerOptionsFlow(e); f.hass=h
        return await getattr(f,"async_step_"+step)(None)
    r=asyncio.run(go())
    keys=[]
    for k,v in r["data_schema"].schema.items():
        s=getattr(v,"schema",None)
        keys+= [str(x) for x in s.schema] if hasattr(s,"schema") else [str(k)]
    return r, keys
@block("preset_warning_pages")
def _():
    out=[]
    for zm in ("off","on"):
        for step in ("thermal_model","thermal_model_zones"):
            r,keys=page({"building_preset_enabled":True,"two_zone_mode":zm},step,"de")
            missing=[k for k in ("house_thermal_mass","house_heat_loss_coefficient","slab_thermal_mass","slab_heat_transfer") if k not in keys]
            out.append((zm,step,"warning_shown" if r["description_placeholders"].get("preset_warning") else "no_warning","named_fields_absent=%d"%len(missing)))
    langs={l:bool(CF.PRESET_WARNING.get(l)) for l in ("en","sv","de","fi","nb","da")}
    return f"{out} languages={langs}"
@block("dhw_lp_second_pass_return")
def _():
    real=DP.linprog; cls=next(c for c in vars(DP).values() if isinstance(c,type) and hasattr(c,"_plan_dhw_min_cost")); meth=cls._plan_dhw_min_cost; out=[]
    for failing_call in (1,2):
        n=[0]; rets=[]
        def lp(*a,**k):
            n[0]+=1
            if n[0]==failing_call: raise RuntimeError("boom")
            return real(*a,**k)
        def wrap(self,*a,**k):
            r=meth(self,*a,**k); rets.append("plan" if r is not None else "None"); return r
        DP.linprog=lp; cls._plan_dhw_min_cost=wrap; logs.clear()
        m=96; st=datetime(2026,1,14); prices=np.asarray(PR.prices("winter_typical",st))[:m]
        opt=O.HeatPumpOptimizer(TM.ThermalModel(TM.ThermalParameters.from_config(PR.house())),O.OptimizationConfig())
        opt.optimize(inputs=PR.solve_inputs(initial_state=TM.ThermalState(room_temperature=21.0,dhw_temperature=47.0),prices=prices,outdoor_temps=np.full(m,-5.0),start_time=st))
        out.append((f"fail_call{failing_call}",rets,bool(grab("greedy"))))
    DP.linprog=real; cls._plan_dhw_min_cost=meth
    return f"(linprog call that raises, planner returns, 'using greedy planner' logged)={out}"
@block("skip_reason_first_cycle")
def _():
    c=coord({**_LC_DATA})
    return f"_close_fabric_interval on first cycle -> {c._close_fabric_interval()!r} (no baseline, though nothing about hot water, heater or power)"
@block("radiation_read_with_default_source")
def _():
    c=coord({**_LC_DATA,"solar_radiation_entity":"sensor.rad"},{"sensor.rad":FakeState("321",unit="W/m²",last_updated=datetime.now(timezone.utc))})
    asyncio.run(c._update_current_state())
    return f"source={c._solar_forecast_source()} solar_radiation read={c._current_state.solar_radiation}"
