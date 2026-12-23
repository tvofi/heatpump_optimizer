import asyncio, sys, logging, dataclasses, inspect, types
from pathlib import Path
from datetime import datetime, timedelta
from unittest import mock
logging.disable(logging.CRITICAL)
H0=Path(__file__).resolve().parent.parent
sys.path[:0]=["tests/hastub","tests","custom_components",str(H0/"s8"),str(H0/"s11")]
import numpy as np
import sv_check as V
from homeassistant.util import dt as dt_util
from harness import FakeHass, FakeEntry
from profiles import solve_inputs
from heatpump_optimizer import (room_source as rs, coordinator as co, boost, const as c, slab_seed as ss, pump_arbiter as pa,
    supply_hold as sh, fault_hold, draw_range as dr, services, config_flow as cf, thermal_model as tm, optimizer as op, sensor)
NOW=V.NOW

def r11():
    out=[]
    for flow_name in ("options",):
        for page, data in (("modbus_prefill",{"dhw_enabled":False}),("hot_water",{"dhw_enabled":False})):
            e=FakeEntry(data=data); h=FakeHass({}); h.config_entries.entries.append(e)
            f=cf.HeatPumpOptimizerOptionsFlow(e); f.hass=h
            if page=="modbus_prefill": f._prefill=(None,("dhw_windows",),{})
            r=asyncio.run(getattr(f,"async_step_"+page)({"dhw_windows":"06:00-08:00","after_save":"close"}))
            cfg={**e.data,**e.options,**(r.get("data") or {})}
            out.append((page,str(r.get("type")),r.get("errors"),cfg.get("dhw_windows"),"dhw_on=%s"%tm.dhw_enabled_from_config(cfg)))
    return out

def r13():
    x=V._pump(); calls=[]
    async def go():
        await pa.apply(x,NOW)
        first=[(s,p.get("value")) for d,s,p in x.hass.services.calls if d=="number"]
        x.hass.states.set("number.flow",V.st(first[-1][1],min=20,max=60,step=1))
        x.hass.services.calls.clear()
        await pa.apply(x,NOW+timedelta(minutes=10))
        x.hass.states.set("number.flow",V.st(48,min=20,max=60,step=1))
        await pa.apply(x,NOW+timedelta(minutes=20))
        x.hass.services.calls.clear()
        x._mode="off"
        await pa.apply(x,NOW+timedelta(minutes=30))
        return first,[(s,p.get("value")) for d,s,p in x.hass.services.calls if d=="number"]
    f,o=asyncio.run(go())
    return f"value before first write 35; first write {f}; hand edit 48; Off writes {o}"

def r17():
    x=V._pump(low="45")
    async def go():
        x._current_action={}
        inp=V._inp(x,plan=V.plan(1.0),plan_stale=False,mode="auto")
        with mock.patch.object(x,"arbiter_inputs",lambda:inp):
            await pa.apply(x,NOW)
    asyncio.run(go())
    return f"apply() with low-limit sensor 45: number writes {[p.get('value') for d,s,p in x.hass.services.calls if d=='number']}"

def r31():
    out={}
    for unit in ("flow","return"):
        x=V._pump({"space_setpoint_unit":unit}); x.hass.states.set("number.flow",V.st(35,min=10,max=60,step=1))
        x.hass.states.set("sensor.ret",V.st("unavailable"))
        i=V._inp(x,plan=None,plan_stale=True,mode="auto")
        a=pa._floor_on_c(i,None)
        cmd=pa.desired(x,i,None,NOW)
        out[unit]=("floor_no_reading",a,"not_in_charge_write",cmd.space_setpoint)
    return out

def r38():
    res={}
    for cap in (None,1.0):
        p=tm.ThermalParameters.from_config({"heat_pump_max_power":5.0,"dhw_enabled":False,"mixing_valve_mode":"none"})
        oc=op.OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21,min_temp=19,max_temp=23,comfort_temp_day=21,comfort_temp_night=20)
        o=op.HeatPumpOptimizer(tm.ThermalModel(p),oc); n=96
        st=tm.ThermalState(room_temperature=18.0,slab_temperature=19,outdoor_temperature=-20,upper_floor_temperature=18,lower_floor_temperature=18,dhw_temperature=50)
        r=o.optimize(inputs=solve_inputs(initial_state=st,prices=np.ones(n),outdoor_temps=np.full(n,-20.0),start_time=datetime(2026,1,15),
                    power_caps_extra=None if cap is None else np.full(n,cap)))
        reasons=sorted(set(getattr(r,"space_reasons",None) or getattr(r,"reasons",[]) or []))
        res[cap]=(float(np.min(r.room_temperatures)) if hasattr(r,"room_temperatures") else None, reasons, getattr(r,"power_cap_breach_c",None) if not hasattr(getattr(r,"power_cap_breach_c",None),"max") else float(np.max(r.power_cap_breach_c)))
    pk=Path("custom_components/heatpump_optimizer")
    res["publishers"]={f:(pk/f).read_text().count("power_cap_breach") for f in ("sensor.py","binary_sensor.py","payload.py","climate.py")}
    return res

def r42():
    cfg={c.CONF_ROOM_SOURCE_A_KIND:"stove","room_source_a_temp_entity":"sensor.st","room_source_a_switch_entity":"switch.st"}
    x=V.coord(cfg,{"sensor.st":V.st(20),"switch.st":V.st("off")})
    async def go():
        states=rs.states_for(x)
        states["a"]=dataclasses.replace(states.get("a",rs.SlotState()),stored_kwh=3.0,unknown=False,coeff_kw_per_k=0.123,coeff_samples=50,tau_h=2.7,tau_samples=30)
        await boost.persist_room_source(x,x.effective_config,throttle=False)
        before=await boost._room_source_store(x).async_load()
        for s in [*co._restored_stores(x),x._snapshot_store]: s.async_wait_for_read=mock.AsyncMock()
        ok=await co.async_factory_reset(x,"learned")
        after=await boost._room_source_store(x).async_load()
        return ok,before,after
    return asyncio.run(go())

def r53():
    seen=[]
    m=types.SimpleNamespace(update_slab_from_return_temp=lambda s,v:seen.append(v))
    st=types.SimpleNamespace(room_temperature=21.0)
    sig=types.SimpleNamespace(defrosting=False,mode_observed=False,mode=types.SimpleNamespace(dhw=False,space_heat=True))
    ss.seed(m,st,21.0+ss.SLAB_SEED_MAX_ABOVE_ROOM_K+5,sig); hot=list(seen)
    ss.seed(m,st,25.0,sig)
    return f"bound {ss.SLAB_SEED_MAX_ABOVE_ROOM_K}: slab seeded by a warm reading {hot}; by 25.0 (control) {seen}"

def r57():
    x=V._pump({"heat_pump_switch_entity":"switch.hp","heat_pump_fault_entity":"binary_sensor.fault"})
    now=dt_util.now()
    from harness import FakeState
    x.hass.states.set("switch.hp",FakeState("off",last_updated=now,last_changed=now,attributes={}))
    held=pa.state_for(x); wr=[]
    async def w(on): wr.append(on)
    inp=lambda:V._inp(x,plan=V.plan(2.0),plan_stale=False,mode="auto",action={})
    got={}
    for m in (1,5,9,11):
        t=now+timedelta(minutes=m)
        got[m]=sh.hold_supply(held,inp,boost.held_for(x),True,t)
    return f"ON write asked m minutes after a hand OFF -> {got} (None = held back)"

def r62():
    out=[]
    for learned in (4.0,6.0,3.7):
        draw=types.SimpleNamespace(ceiling_since=lambda:None,ceiling=[1]*99,learned_max_kw=lambda n,learned=learned:learned)
        params=types.SimpleNamespace(min_electrical_power=1.0,max_electrical_power=4.0)
        fn=[f for n,f in inspect.getmembers(dr,inspect.isfunction) if "SolveBand(cfg_max" in inspect.getsource(f)][0]
        with mock.patch.object(dr,"_bottom_fields",lambda *a:{"learned_min_kw":None,"min_source":"configured"}), mock.patch.object(dr,"solve_approach",lambda *a:None), mock.patch.object(dr,"SolveBand",lambda *a,**k:a):
            sg=inspect.signature(fn).parameters
            kw={"draw":draw,"params":params,"cap":types.SimpleNamespace(plan_writes_power=lambda:False),"applies_floor":False,"now_s":0.0}
            a=fn(**{k:kw[k] for k in sg})
        out.append((learned,"configured 4.0",a[4]))
    return out

def r63():
    ents=[types.SimpleNamespace(entry_id=i,runtime_data=types.SimpleNamespace(async_update_listeners=None)) for i in ("a","b")]
    pressed=[]
    async def press(coord,*a,**k): pressed.append(coord)
    with mock.patch.object(services,"_loaded_entries",lambda h,eid:[e for e in ents if eid in (None,e.entry_id)]), mock.patch.object(services,"_refuse_hot_water_without_tank",lambda *a:None), \
         mock.patch.object(services,"_boost_minutes",lambda *a:None), mock.patch.object(services.boost,"set_channel",lambda *a,**k:None), mock.patch.object(services.boost,"press",press):
        out=[]
        for data in ({},{"entry_id":"a"}):
            pressed.clear()
            asyncio.run(services.handle_set_boost(FakeHass(),types.SimpleNamespace(data={"channel":"dhw","active":True,"block":False,**data})))
            out.append(len(pressed))
    return f"entries boosted with entry_id omitted / given: {out}"

def r65():
    hass=FakeHass({}); hass.config.currency="EUR"
    e=FakeEntry(data={"tibber_token":"t","wood_furnace_enabled":True}); f=cf.HeatPumpOptimizerOptionsFlow(e); f.hass=hass
    row=[r for r in cf._OPTION_FIELDS if r.key==c.CONF_WOOD_PRICE_SEK_M3][0]
    res=asyncio.run(getattr(f,"async_step_"+row.page)(None) if hasattr(row,"page") else getattr(f,"async_step_"+row[0])(None))
    units={}
    def walk(sch):
        for k,v in sch.schema.items():
            if hasattr(v,"schema") and hasattr(v.schema,"schema"): walk(v.schema)
            elif str(k)==c.CONF_WOOD_PRICE_SEK_M3: units["wood"]=v.config.get("unit_of_measurement")
    walk(res["data_schema"])
    conv=[l.strip() for p in ("services.py","coordinator.py","entry_config.py","thermal_model.py","optimizer.py") for l in (Path("custom_components/heatpump_optimizer")/p).read_text().splitlines() if "SEK" in l and "wood" in l.lower() and "*" in l]
    return f"HA currency EUR: options wood price field unit {units}; SEK conversion lines on the path {conv}"

def r19():
    from heatpump_optimizer import room_source as R
    rows=[f for f in cf._OPTION_FIELDS if str(getattr(f,'key','')).startswith('room_source_a_')]
    out={}
    for kind in ("stove","air-to-air"):
        sp=R.specs({c.CONF_ROOM_SOURCE_A_KIND:kind,"room_source_a_temp_entity":"sensor.t"})
        out[kind]={k:getattr(sp[0],k) for k in ("firing_kwh","burn_hours","decay_hours","factor") if hasattr(sp[0],k)} if sp else None
    e=FakeEntry(data={"tibber_token":"t",c.CONF_ROOM_SOURCE_A_KIND:"stove"}); f=cf.HeatPumpOptimizerOptionsFlow(e); f.hass=FakeHass({})
    res=asyncio.run(f.async_step_building())
    sug={}
    def walk(sch):
        for k,v in sch.schema.items():
            if hasattr(v,"schema") and hasattr(v.schema,"schema"): walk(v.schema)
            elif str(k).startswith("room_source_a_") and getattr(k,"description",None): sug[str(k)[14:]]=k.description.get("suggested_value")
    walk(res["data_schema"]) if res.get("data_schema") else None
    return out, "form suggested", sug

for fn in () if __name__!='__main__' else (r11,r13,r17,r31,r38,r42,r53,r57,r62,r63,r65,r19):
    if len(sys.argv)>1 and fn.__name__ not in sys.argv[1:]: continue
    try: print(fn.__name__, fn())
    except Exception as ex:
        import traceback; print(fn.__name__,"ERR",repr(ex), traceback.format_exc().splitlines()[-3:])

def r13b():
    x=V._pump()
    async def go():
        from heatpump_optimizer import off_restore
        await pa.apply(x,NOW)
        a=await off_restore.async_armed_entry(x.hass,x.entry,pa.CONSUMER)
        w=[p.get("value") for d,s,p in x.hass.services.calls if d=="number"][-1]
        x.hass.states.set("number.flow",V.st(w,min=20,max=60,step=1))
        await pa.apply(x,NOW+timedelta(minutes=10))
        x.hass.states.set("number.flow",V.st(48,min=20,max=60,step=1))
        await pa.apply(x,NOW+timedelta(minutes=20))
        b=await off_restore.async_armed_entry(x.hass,x.entry,pa.CONSUMER)
        return a,w,b
    a,w,b=asyncio.run(go())
    return f"baseline at first write {a}; written {w}; after hand edit to 48 baseline {b}"

def r38b():
    out={}
    for cap in (None,0.5):
        p=tm.ThermalParameters.from_config({"heat_pump_max_power":5.0,"dhw_enabled":False,"mixing_valve_mode":"none"})
        oc=op.OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21,min_temp=19,max_temp=23,comfort_temp_day=21,comfort_temp_night=20)
        o=op.HeatPumpOptimizer(tm.ThermalModel(p),oc); n=96
        st=tm.ThermalState(room_temperature=19.5,slab_temperature=20,outdoor_temperature=-20,upper_floor_temperature=19.5,lower_floor_temperature=19.5,dhw_temperature=50)
        r=o.optimize(inputs=solve_inputs(initial_state=st,prices=np.ones(n),outdoor_temps=np.full(n,-20.0),start_time=datetime(2026,1,15),
                    power_caps_extra=None if cap is None else np.full(n,cap)))
        f=dataclasses.asdict(r)
        rk={k:sorted(set(map(str,v))) for k,v in f.items() if "reason" in k and v is not None and hasattr(v,"__iter__") and not isinstance(v,str)}
        br={k:(float(np.max(v)) if v is not None else None) for k,v in f.items() if "breach" in k}
        out[cap]=(round(float(min(f["room_temp_trajectory"])),2),rk,br)
    return out

def r19b():
    e=FakeEntry(data={"tibber_token":"t",c.CONF_ROOM_SOURCE_A_KIND:"stove"}); f=cf.HeatPumpOptimizerOptionsFlow(e); f.hass=FakeHass({})
    res=asyncio.run(f.async_step_building())
    info=[str(res.get("type")),res.get("step_id"),res.get("menu_options")]
    if res.get("menu_options"):
        step=[m for m in res["menu_options"] if "describe" not in m][0]
        res=asyncio.run(getattr(f,"async_step_"+step)())
    sug={}
    def walk(sch):
        for k,v in sch.schema.items():
            if hasattr(v,"schema") and hasattr(v.schema,"schema"): walk(v.schema)
            elif str(k).startswith("room_source_a_"): sug[str(k)[14:]]=((getattr(k,"description",None) or {}).get("suggested_value"), k.default() if callable(getattr(k,"default",None)) else None)
    if res.get("data_schema"): walk(res["data_schema"])
    return info, res.get("step_id"), "(suggested,default) per field", sug

def r57b():
    x=V._pump({"heat_pump_switch_entity":"switch.hp"})
    now=dt_util.now()
    x.hass.states.set("switch.hp",V.st("off"))
    held=pa.state_for(x)
    inp=lambda:V._inp(x,plan=V.plan(2.0),plan_stale=False,mode="auto",action={})
    got={}
    age=[0]
    for m in (0.5,1,5,9,11):
        with mock.patch.object(sh,"switch_age",lambda s,n,m=m:timedelta(minutes=m)):
            got[m]=sh.hold_supply(held,inp,boost.held_for(x),True,now)
    return f"ON write m minutes after the switch went off -> {got} (None = held back; MIN_PAUSE {sh.MIN_PAUSE})"

async def _press(coord,*a,**k): _PRESSED.append(coord)
_PRESSED=[]
def r63b():
    ents=[types.SimpleNamespace(entry_id=i,runtime_data=types.SimpleNamespace(async_update_listeners=None),async_create_background_task=lambda *a,**k:None) for i in ("a","b")]
    with mock.patch.object(services,"_loaded_entries",lambda h,eid:[e for e in ents if eid in (None,e.entry_id)]), mock.patch.object(services,"_refuse_hot_water_without_tank",lambda *a:None), \
         mock.patch.object(services,"_boost_minutes",lambda *a:None), mock.patch.object(services.boost,"set_channel",lambda *a,**k:None), mock.patch.object(services.boost,"press",_press):
        out=[]
        for data in ({},{"entry_id":"a"}):
            _PRESSED.clear()
            asyncio.run(services.handle_set_boost(FakeHass(),types.SimpleNamespace(data={"channel":"dhw","active":True,"block":False,**data})))
            out.append(len(_PRESSED))
    return f"real handle_set_boost, two entries: boosted with entry_id omitted/given = {out}; _loaded_entries(None) source: " + inspect.getsource(services._loaded_entries).split('"""')[-1].strip()[:160].replace("\n"," ")

for fn in () if __name__!='__main__' else (r13b,r38b,r19b,r57b,r63b):
    if len(sys.argv)>1 and fn.__name__ not in sys.argv[1:]: continue
    try: print(fn.__name__, fn())
    except Exception as ex:
        import traceback; print(fn.__name__,"ERR",repr(ex), traceback.format_exc().splitlines()[-3:])

def _sug(res):
    sug={}
    def walk(sch):
        for k,v in sch.schema.items():
            if hasattr(v,"schema") and hasattr(v.schema,"schema"): walk(v.schema)
            elif str(k).startswith("room_source_a_"): sug[str(k)[14:]]=(getattr(k,"description",None) or {}).get("suggested_value")
    if res.get("data_schema"): walk(res["data_schema"])
    return sug
def r19c():
    e=FakeEntry(data={"tibber_token":"t"}); h=FakeHass({}); h.config_entries.entries.append(e)
    f=cf.HeatPumpOptimizerOptionsFlow(e); f.hass=h
    async def go():
        r0=await f.async_step_building()
        r=await f.async_step_building({"room_source_a_kind":"stove","room_source_a_surface_entity":"sensor.t","after_save":"close"})
        cfg={**e.data,**e.options,**(r.get("data") or {})}
        e.options=cfg
        r2=await cf.HeatPumpOptimizerOptionsFlow(e).__class__.async_step_building(_f2())
        return r, {k:v for k,v in cfg.items() if k.startswith("room_source")}, r2
    def _f2():
        g=cf.HeatPumpOptimizerOptionsFlow(e); g.hass=h; return g
    r,stored,r2=asyncio.run(go())
    return str(r.get("type")), r.get("errors"), "stored", stored, "reopened suggested", _sug(r2)
if __name__=="__main__" and "r19c" in sys.argv:
    try: print("r19c",r19c())
    except Exception as ex:
        import traceback; print("r19c ERR",repr(ex), traceback.format_exc().splitlines()[-6:])
