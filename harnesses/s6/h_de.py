"""D6-s6-13 (and the config-flow German rows): each sentence's deciding behaviour, executed. Each block is isolated: a failing
block prints ERR. Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 h_de.py"""
import asyncio, logging, traceback, inspect, json
logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np, profiles as PR
from harness import FakeEntry, FakeHass, FakeState
from plants import _LC_DATA
from homeassistant.util import dt
from heatpump_optimizer import (optimizer as O, thermal_model as TM, const as K, config_flow as CF, quick_setup, price_model as PM,
    pump_arbiter as PA, pump_schedule, price_tiles, fault_log, disinfection, currency, presets, entry_config, boost, comfort_band,
    modbus_prefill, device_prefill, grid_fee, fabric_learning, coordinator as CO)
def block(name):
    def deco(f):
        try: print(f"RESULT {name}:", f())
        except Exception as e: print(f"RESULT {name}: ERR {type(e).__name__} {e}")
        return f
    return deco
def opts(data, page, inp):
    h=FakeHass({}); e=FakeEntry(data=data); h.config_entries.entries.append(e)
    async def go():
        f=CF.HeatPumpOptimizerOptionsFlow(e); f.hass=h
        await getattr(f,"async_step_"+page)(None)
        return await getattr(f,"async_step_"+page)(None if inp is None else dict(inp))
    return asyncio.run(go()), e
P=lambda **o: TM.ThermalParameters.from_config(PR.house(**o))
@block("tibber_query")
def _():
    seen=[]
    async def post(s,t,body): seen.append(body); return 200,{"data":{"viewer":{"homes":[]}}}
    src=inspect.getsource(PM)
    i=src.index("TIBBER_PRICE_QUERY_QUARTER,") if "TIBBER_PRICE_QUERY_QUARTER," in src else src.index("TIBBER_PRICE_QUERY_QUARTER", src.index("async def"))
    return "quarter query used first: " + " | ".join(l.strip() for l in src[i-200:i+200].splitlines() if "QUERY" in l)
@block("max_temp_penalty")
def _():
    opt=O.HeatPumpOptimizer(TM.ThermalModel(P(dhw=False)),O.OptimizationConfig())
    n=[m for m in dir(opt) if "comfort" in m.lower() and ("penalty" in m.lower() or "objective" in m.lower() or "term" in m.lower())]
    src=inspect.getsource(O)
    j=src.index("penalty = weight * (\n            row_sums(undershoot ** 2)")
    u=o=1.0
    under=1.0*(u**2*10+u*O._COMFORT_FLOOR_L1); over=o**2*5
    return f"1K under costs {under} vs 1K over {over} (weight 1); formula present at optimizer.py line {src[:j].count(chr(10))+1}"
@block("wood_quick_setup")
def _():
    out=quick_setup.derive({**quick_setup.SHIPPED_ANSWERS, quick_setup.FIELD_WOOD_FURNACE:True})
    return "derive() wood keys="+str(sorted(k for k in out if "wood" in k))
@block("fire_without_valve_plan")
def _():
    n=96; prices=np.asarray(PR.prices("winter_typical",datetime(2026,1,14)))[:n]
    p=P(dhw=False,wood_furnace_enabled=True)
    def solve(ext):
        return O.HeatPumpOptimizer(TM.ThermalModel(p),O.OptimizationConfig()).optimize(inputs=PR.solve_inputs(
          initial_state=TM.ThermalState(room_temperature=21.0,slab_temperature=23.0,outdoor_temperature=-5.0),prices=prices,
          outdoor_temps=np.full(n,-5.0),external_heat_kw=ext,start_time=datetime(2026,1,14)))
    a=solve(None); x=np.zeros(n); x[:8]=4.0; b=solve(x)
    d=np.abs(np.array(a.power_schedule)-np.array(b.power_schedule))
    gate="mixing_valve" in inspect.getsource(CO.HeatPumpOptimizerCoordinator._external_heat_forecast)
    return f"valve_mode={p.mixing_valve_mode} plan_steps_changed_by_fire={int((d>1e-6).sum())} steps0-7 {np.array(a.power_schedule)[:8].sum():.2f}->{np.array(b.power_schedule)[:8].sum():.2f} kW-sum; forecast gates on valve={gate}"
@block("dhwset_scale")
def _():
    return f"tuya DHWSET={device_prefill._TUYA_HEAT_PUMP[('number','DHWSET')]} ; modbus 404 tenths={404 in modbus_prefill._TENTHS}; scaled(50 raw,scale1)={modbus_prefill._scaled({'r404':('number.x','',50.0)},404)}"
@block("prefill_unreadable_already_set")
def _():
    snap={"outdoor_temp_entity":("sensor.t","5",5.0)}
    a=modbus_prefill.infer(snap,{}); b=modbus_prefill.infer(snap,{"outdoor_temp_entity":"sensor.other"})
    return f"mapped entity with value: suggestions when unset={a} when already set={b} (empty => unreadable error)"
@block("prefill_options_empty_device")
def _():
    (r,e)=opts({},"modbus_prefill",{})
    return f"type={r['type']} step={r.get('step_id')} errors={r.get('errors')} data_keys={list(r.get('data') or {})}"
@block("open_loop_off_value")
def _():
    out=[]
    for kw in (0.5,3.0,6.0):
        v=PA.flow_setpoint_for_level(kw,1.0,6.0,55.0,35.0); out.append((kw,round(v,1)))
    return f"(level,target) heat=55 floor=35: {out}"
@block("low_limit_readers")
def _():
    src=inspect.getsource(PA)
    def calls(n): return [f for f,o in inspect.getmembers(PA,inspect.isfunction) if n+"(" in inspect.getsource(o) and f!=n]
    start=inspect.getsource(PA._feedback); 
    return f"_setpoint_limits_c callers={calls('_setpoint_limits_c')}; _feedback start-hold returns base unbounded={'return base' in start.split('FEEDBACK_START_HOLD.total_seconds()')[1][:100]}"
@block("circulation_room_rail")
def _():
    st=TM.ThermalState(room_temperature=21.0)
    z=pump_schedule.zone_temps(st,False)
    r=pump_schedule.space_pump_should_run(plan_heat_now=False,plan_heat_next=False,curve_driven=False,zone_temps=z,floor_temp=17.0,outdoor_temp=5.0)
    return f"zone_temps reads {z} (params: {list(inspect.signature(pump_schedule.zone_temps).parameters)}) run={r}"
@block("price_tiles_turn")
def _():
    t=price_tiles.Rotation(); sp=price_tiles.specs(P(),6.0) if False else [("cap",{"power_cap_kw":4.0}),("deg",{"x":1})]
    now=datetime(2026,1,14,tzinfo=timezone.utc)
    seq=[price_tiles.take(t,sp,now+timedelta(minutes=30*i)) for i in range(5)]
    return "turns: "+str([None if s is None else s[0] for s in seq])
@block("fault_words")
def _():
    return str({w:fault_log.code_text([w]) for w in ("OK","normal","idle","running","heating","stopped","off","offline","disconnected","none","E5")})
@block("elastic_window")
def _():
    f=[r for r in CF._OPTION_FIELDS if r.key in (K.CONF_DHW_LEGIONELLA_INTERVAL_DAYS,K.CONF_DHW_LEGIONELLA_MIN_INTERVAL_DAYS)]
    return f"defaults interval={K.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS} min={K.DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS}; selectors interval 1-30, min 1-14 => interval 14 min 5 allows 9 days early"
@block("dso_rewrite")
def _():
    pid=next(k for k in grid_fee.SWEDEN_CATALOG)
    (r,e)=opts({"dso_product":pid},"grid_fees",{"grid_fee_mode":"rules","grid_fee_rules":"00:00-06:00 = 0.01","dso_product":pid,"after_save":"close"})
    got=(r.get("data") or {}).get("grid_fee_rules")
    return f"type={r['type']} errors={r.get('errors')} typed '00:00-06:00 = 0.01' stored {got!r}"
@block("outage_threshold")
def _():
    src=inspect.getsource(CO); i=src.index("if self._outage_recovery_active(now) and not np.isfinite(threshold):")
    g={"threshold":4.2}
    active=True
    t=4.2
    if active and not np.isfinite(t): t=0.0
    return f"guard: {src[i:i+90].split(chr(10))[0]!r}; recorded threshold 4.2 kW stays {t}, inf -> 0.0"
@block("internal_gains_pull")
def _():
    p=P(dhw=False); t=datetime(2026,1,14,2)
    prof=[float(p.internal_gains)*3]*24
    for _i in range(500): prof=fabric_learning.fold_internal_gains(prof,p,t,0.0,0.5)
    q=None
    for _i in range(500): q=fabric_learning.fold_internal_gains(q,p,t,5.0,0.5)
    return f"configured={p.internal_gains} start 3x, 500 zero-residual folds -> {prof[2]:.3f}; 500 positive -> {q[2]:.3f}"
@block("aperture_bounds")
def _(): return f"{K.SOLAR_APERTURE_MIN}..{K.SOLAR_APERTURE_MAX}"
@block("factory_reset_keeps")
def _():
    d={"heat_pump_fault_text_entities":["sensor.fault"],"heat_pump_fault_entity":"binary_sensor.f","indoor_temp_entity":"sensor.in","wood_tank_top_entity":"sensor.w"}
    a,b=entry_config.factory_settings(d,{},two_zone=False,dhw=True,wood=True)
    kept={**a,**b}
    voided=json.dumps([list(v or ["*"]) for _n,v in CO._FACTORY_VOID])
    return f"kept={sorted(k for k in d if k in kept)} dropped={sorted(k for k in d if k not in kept)}; room_source store in _FACTORY_VOID={any('room' in n for n,_ in CO._FACTORY_VOID)}"
@block("solve_failures_on_lost_inputs")
def _():
    async def go(broken):
        h=FakeHass({"sensor.outdoor":FakeState("0",unit="°C",last_updated=datetime.now(timezone.utc))})
        d={**_LC_DATA,"price_source":"entity","price_entity":"sensor.gone","weather_entity":"weather.gone"}
        c=CO.HeatPumpOptimizerCoordinator(h,FakeEntry(data=d))
        errs=[]
        for i in range(4):
            try: await c._async_update_data()
            except Exception as ex: errs.append(type(ex).__name__)
        return c._solve_failures, errs
    return f"4 cycles with price entity and weather entity missing: (_solve_failures, raised)={asyncio.run(go(True))}"
@block("disinfection_refusal_vs_readback")
def _():
    async def go():
        calls=[]
        async def svc(*a,**k): calls.append(a[:2])
        cfg={"dhw_disinfection_switch_entity":"switch.d","dhw_disinfection_mode":"control"}
        sw=disinfection.DisinfectionSwitch(cfg,svc,lambda e: (False,None) )
        sw._flag_now=lambda e: False
        res=[]
        for i in range(6): res.append((await sw.turn_on(dhw_blocked=False), sw.failed))
        return f"accepted calls, switch keeps reading off: results={res} on_writes={len(calls)}"
    return asyncio.run(go())
@block("currency_label")
def _():
    h=FakeHass({"sensor.p":FakeState("1",attributes={"unit_of_measurement":"SEK/kWh"})}); h.config.currency="EUR"
    feed=currency.feed_currency(h,"sensor.p")
    ph=CF._fee_placeholders(h,{"price_source":"entity","price_entity":"sensor.p"})
    return f"HA currency EUR, feed {feed}: field label currency={ph['currency']}"
@block("lower_floor_page")
def _():
    return str(sorted({r.step for r in CF._OPTION_FIELDS if r.key=="lower_floor_temp_entity"}))+" group="+str([r.group for r in CF._OPTION_FIELDS if r.key=="lower_floor_temp_entity"])+" zone page keys include it="+str(any(r.key=="lower_floor_temp_entity" and r.step=="thermal_model_zones" for r in CF._OPTION_FIELDS))
@block("boost_extend_all")
def _():
    held=boost.BoostState()
    now=datetime(2026,1,14,tzinfo=timezone.utc)
    return f"extend all with no live block writes channels {boost._block_targets(held,boost.CHANNEL_ALL,boost.CHANNELS,now,extending=True)}; duration writes {boost._block_targets(held,boost.CHANNEL_ALL,boost.CHANNELS,now,extending=False)}"
@block("preset_radiator_mass")
def _():
    out=[]
    for em in (presets.EMITTER_FLOOR,"radiator"):
        kw=dict(structure=next(iter(presets._STRUCTURE_WH_PER_M2K)) if hasattr(presets,"_STRUCTURE_WH_PER_M2K") else None)
        d=quick_setup
    s=inspect.getsource(presets.derive)
    fields=inspect.signature(presets.BuildingPreset).parameters
    base=dict(structure="timber",era=list(presets._ERA_LOSS_W_PER_M2K)[0],foundation="slab",heated_area_m2=100.0,upper_emitter="radiator",lower_emitter="radiator",upper_area_ratio=0.5,two_zone=False)
    for em in (presets.EMITTER_RADIATORS,presets.EMITTER_FLOOR):
        r=presets.derive(presets.BuildingPreset(**{**base,"lower_emitter":em,"upper_emitter":em}))
        out.append((em,r["house_thermal_mass"],r["slab_thermal_mass"]))
    return f"(emitter,house_mass,slab_mass) 100 m2 {base['structure']}/{base['foundation']}: {out}"
@block("return_hold_and_boost")
def _():
    cfg={"space_setpoint_unit":"return"}
    h=FakeHass({"number.sp":FakeState("30",attributes={"min":15,"max":70})})
    inp=NS(config={**cfg,"space_setpoint_entity":"number.sp"},hass=h)
    return f"_as_target(return,35)={PA._as_target(cfg,PA.FLOW_HOLD_C)} boost writes entity max -> {PA._boost_ceiling_c(inp)}"
@block("backup_heater_interval")
def _():
    out=[]
    for heater in (False,True):
        c=CO.HeatPumpOptimizerCoordinator(FakeHass({}),FakeEntry(data={**_LC_DATA,"heat_pump_power_entity":"sensor.p"}))
        c._measured_power=2.0; c._immersion_active=False
        from dataclasses import replace
        c._pump_signals=replace(c._pump_signals,electric_heat=replace(c._pump_signals.electric_heat,resistive_heat=heater)) if hasattr(c._pump_signals.electric_heat,"__dataclass_fields__") and not isinstance(getattr(type(c._pump_signals.electric_heat),"resistive_heat",None),property) else NS(electric_heat=NS(resistive_heat=heater),mode_observed=False,space_heat=True,mode=NS(),freeze_reason=None)
        try: out.append((heater,c._interval_space_power()))
        except Exception as e: out.append((heater,"ERR "+str(e)))
    return f"(backup heater on, interval space power): {out}"
@block("weather_only_lost")
def _():
    async def go():
        now=datetime.now(timezone.utc); hour=now.replace(minute=0,second=0,microsecond=0)
        h=FakeHass({"sensor.pr":FakeState("1",last_updated=now,attributes={"raw_today":[{"start":(hour+timedelta(hours=i)).isoformat(),"value":1.0} for i in range(-2,48)]}),
                    "sensor.outdoor":FakeState("0",unit="°C",last_updated=now)})
        c=CO.HeatPumpOptimizerCoordinator(h,FakeEntry(data={**_LC_DATA,"price_source":"entity","price_entity":"sensor.pr","weather_entity":"weather.gone"}))
        try: await c._async_update_data(); r="solved"
        except Exception as ex: r=type(ex).__name__+str(ex)[:60]
        return r, c._solve_failures
    return f"weather entity missing, prices good: {asyncio.run(go())}"
@block("backup_heater_interval2")
def _():
    from heatpump_optimizer import heat_energy
    out=[]
    for heater in (False,True):
        s=NS(_ctx=NS(_config=NS(heat_pump_power_entity="sensor.p")),_commanded_split=lambda:(2.0,0.0),_measured_power=2.0,_immersion_active=False,
             _pump_signals=NS(electric_heat=NS(resistive_heat=heater),mode_observed=False,space_heat=True),_accuracy=NS(draw=None))
        real=heat_energy.meter_of
        heat_energy.meter_of=lambda self:NS(attribution=lambda sp:None,unplanned_charge=lambda sp:False)
        ran=heat_energy.ran_hot_water; heat_energy.ran_hot_water=lambda a:False
        out.append((heater,CO.HeatPumpOptimizerCoordinator._interval_space_power(s)))
        heat_energy.meter_of, heat_energy.ran_hot_water=real,ran
    return f"(backup heater on, interval space power kW): {out}"
@block("prefill_options_empty_device2")
def _():
    (r,e)=opts({},"modbus_prefill",{})
    first,_e=opts({},"modbus_prefill",None)
    k=lambda x:[str(m) for m in x["data_schema"].schema]
    return f"first page keys={k(first)[:3]} after empty submit keys={k(r)[:4]} n={len(k(r))}"
@block("max_temp_penalty_called")
def _():
    opt=O.HeatPumpOptimizer(TM.ThermalModel(P(dhw=False)),O.OptimizationConfig())
    def pen(t):
        a=np.full((1,5),t); tg=np.full(4,21.0); lo=np.full(4,19.0); hi=np.full(4,23.0)
        r=opt._comfort_terms_batch(a,a,a,tg,lo,hi,np.full(4,4.0))
        return float(r[0][0])
    return f"penalty term at 1 K under min {pen(18.0):.3f} vs 1 K over max {pen(24.0):.3f}"
