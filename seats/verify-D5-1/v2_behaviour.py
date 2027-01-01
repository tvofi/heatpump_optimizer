"""V2 (verify-D5-1): production code EXECUTED against the sentence the document or comment states.
Metric: probes whose executed result contradicts the quoted sentence (1) or agrees with it (0); each has a null control where one exists.
Run (root of a copy of the baseline tree): PYTHONPATH=tests/hastub:tests python3 <this>
Expected: see REPORT.md; counts, tolerance 0. Independent of the finder's harness: no import from D5/s1.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k,"1")
import sys,asyncio,time,traceback,types,logging
sys.path[:0]=['tests','custom_components','tools/audit/seat','tools/plan']
logging.disable(50)
from datetime import datetime,timedelta,timezone
import harness,plants
from harness import FakeHass,FakeState,FakeEntry,learners_of
run=asyncio.run; out=[]
def P(f,name,fn):
    try: r=fn(); ok=r[0]; d=r[1:]
    except Exception as e: ok=None; d=traceback.format_exc().strip().split('\n')[-3:]
    out.append((f,name,ok)); print(f"RESULT {f}.{name}={'ERR' if ok is None else int(ok)} contradicted | {str(d)[:420]}",flush=True)
# F02
def quick():
    from heatpump_optimizer import config_flow as cf
    cls=next(v for v in vars(cf).values() if isinstance(v,type) and hasattr(v,'async_step_quick_setup') and not 'Options' in v.__name__ and v.__module__==cf.__name__)
    fl=cls(); fl.hass=FakeHass({}); fl.hass.config_entries=getattr(fl.hass,'config_entries',None); fl.context={}
    r1=run(fl.async_step_quick_setup(None)); first=r1.get('step_id')
    r2=run(fl._after_device_page()); return first=='device_prefill' and r2.get('step_id')=='quick_setup',cls.__name__,first,r2.get('step_id')
P('F02','prefill_runs_before_questions',quick)
# F03
def off_row():
    c=plants._PaCoord(plants._PA_TUYA,duties="ssss"); plants._pa_run(c,0); c.hass.services.calls.clear()
    c.device("select.pump_mode","Heating"); plants._pa_turn_off(c); w=c.writes()
    n=plants._PaCoord(plants._PA_TUYA,duties="ssss",duty="off"); plants._pa_turn_off(n)
    return any(x[1]=='select_option' for x in w),'writes on Off',w,'null duty off',n.writes()
P('F03','turning_off_writes_mode_row',off_row)
def night():
    from heatpump_optimizer import pump_arbiter as pa, quiet_windows as q, pump_mode
    from heatpump_optimizer.entry_config import EntryConfig
    res={}
    for mode in("Heating","Cooling"):
        c=plants._PaCoord(plants._PA_TUYA,duties="ssss"); c.device("select.pump_mode",mode)
        c._config=EntryConfig.from_mapping({**dict(c._config),"quiet_silent_windows":"22:00-06:00"}) if hasattr(c._config,'keys') else c._config
        got=[]; real=pa._write
        async def w(co,inp,slot,value,now,*a,**k): got.append((slot,value)) if value is not None else None; return True
        r1,pa._write=pa._write,w; r2=q.gchv_schedule_ready; q.gchv_schedule_ready=lambda *a:True
        r3=q.silent_control_usable if hasattr(q,'silent_control_usable') else None
        try: plants._pa_run(c,0)
        finally: pa._write=real; q.gchv_schedule_ready=r2
        res[mode]=got
    return any('night' in s for s,_ in res['Cooling']) and not any(s=='mode' for s,_ in res['Cooling']),res
P('F03','night_registers_written_in_cooling',night)
def freq():
    from heatpump_optimizer import freq_control as fc, pump_mode
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    res={}
    for mode in("Heating","Cooling"):
        h=FakeHass({"number.freq":FakeState("45",attributes={"min":20.0,"max":120.0}),"select.m":FakeState(mode,attributes={"options":list(plants._PA_TUYA)})})
        c=C(h,FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home","compressor_freq_entity":"number.freq","freq_control_mode":"control","heat_pump_mode_entity":"select.m","pump_duty_mode":"control"}))
        c._measured_power,c._freq_last_write=2.0,None; c._current_action={"power":1.5,"dhw_power":0.5}
        for _ in range(fc.FREQ_MIN_SAMPLES+1): learners_of(c).freq_map.observe(45.0,2.0,20.0,120.0)
        run(c._command_frequency()); res[mode]=[d for a,b,d in h.services.calls if a=='number']
    return bool(res['Cooling']),res
P('F03','frequency_written_in_cooling',freq)
def nocool():
    from heatpump_optimizer import supply_hold as sh
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    res={}
    for duty in("observe","off"):
      for opt in(True,False):
        h=FakeHass({"select.hp":FakeState("Cooling",attributes={"options":list(plants._PA_TUYA)},last_updated=datetime.now(timezone.utc)),"switch.hp":FakeState("on")})
        c=C(h,FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home","heat_pump_mode_entity":"select.hp","heat_pump_switch_entity":"switch.hp","pump_duty_mode":duty,"no_cooling_circuit":opt})); c._mode="auto"; c.entry.runtime_data=c
        from heatpump_optimizer import pump_arbiter as pa
        r=run(sh.return_heating(c.entry,pa.state_for(c),c.arbiter_inputs())); res[duty,opt]=[(a,b,d.get('option')) for a,b,d in h.services.calls]
    return bool(res['observe',True]) and bool(res['off',True]) and not res['observe',False],res
P('F03','mode_written_under_observe_and_off',nocool)
def circ():
    from heatpump_optimizer import circulation as ci, off_restore as o
    res={}
    for start in("off","on"):
        h=FakeHass({"switch.p":FakeState(start)}); key=next(k for k in('space_circulation_pump_entity','circulation_pump_entity','space_pump_entity') if hasattr(ci._ENTITY_OF[ci.SPACE](ci.EntryConfig.from_mapping({k:'switch.p'})),'upper'))
        cfg=ci.EntryConfig.from_mapping({key:"switch.p"}); e=FakeEntry(data={key:"switch.p"},entry_id='circ'+start) 
        run(ci.command(h,e,cfg,ci.SPACE,start=="off","t")); h.states.get("switch.p").state="on" if start=="off" else "off"
        h.services.calls.clear(); run(o.async_cycle(h,e,cfg,True,False)); res[start]=[(a,b) for a,b,_ in h.services.calls]
    return ('homeassistant','turn_off') in res['off'],res
P('F03','circulation_pump_handed_back_off',circ)
def idle():
    from heatpump_optimizer import pump_arbiter as pa,boost
    c=plants._PaCoord(plants._PA_TUYA,duties="----"); c._thermal_params.dhw_enabled=True; now=plants._PA_T0
    a=pa._row_mode(c,c.arbiter_inputs(),"idle",now); r=boost.blocks; boost.blocks=lambda *_:(True,False)
    try: b=pa._row_mode(c,c.arbiter_inputs(),"idle",now)
    finally: boost.blocks=r
    return a is None and b is not None,a,b
P('F03','idle_step_can_write_mode',idle)
# F04
from heatpump_optimizer import accuracy as ac, thermal_model as tm, const as K, external_heat as eh
P('F04','power_meter_alone_measures_no_cop',lambda:(not tm.probe_install({K.CONF_POWER_ENTITY:'s.p'}).cop_measured(False) and ac.cop_observability(electric=True,measured_heat=False,estimated=False)==ac.COP_NOT_MEASURABLE,ac.COP_NOT_MEASURABLE,'null, heat too:',tm.probe_install({K.CONF_POWER_ENTITY:'s.p',K.CONF_THERMAL_POWER_ENTITY:'s.h'}).cop_measured(False)))
P('F04','cop_sensor_without_heat_is_measured',lambda:(ac.cop_observability(electric=True,measured_heat=False,estimated=False,sensor=True)==ac.COP_SENSOR,tm.probe_install({K.CONF_POWER_ENTITY:'s.p',K.CONF_COP_ENTITY:'s.c'}).cop_measured(False)))
P('F04','flow_heat_counts',lambda:(tm.probe_install({K.CONF_POWER_ENTITY:'p',**{k:'sensor.x' for k in tm.FLOW_HEAT_KEYS}}).measured_heat,))
# F05
def wood():
    def go(top,bot):
        d=eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True,wood_tank_volume_l=1000.0)); 
        return d.update(eh.ExternalHeatObservation(now=datetime(2026,1,1,tzinfo=timezone.utc),override=True,outlet_temp=60.0,wood_top=top,wood_bottom=bot,hp_tank_temp=45.0,space_demand_kw=4.0)).free_heat_kw
    return eh.wood_mean_temperature(None,70.0) is None and go(None,70.0)==0 and go(75.0,None)>0,'bottom only',go(None,70.0),'top only',go(75.0,None),'both',go(75.0,70.0)
P('F05','bottom_probe_alone_gives_no_free_heat',wood)
P('F05','hot_top_cold_bottom_not_spent',lambda:(eh.wood_surplus_k(85.0,30.0,45.0)>2,'surplus K',eh.wood_surplus_k(85.0,30.0,45.0),'uniform warm, mean over tank by 1:',eh.wood_surplus_k(46.0,46.0,45.0)))
# F07
def sysid():
    import inspect
    from heatpump_optimizer import sysid as s
    return s.SLAB_INTERCEPT_PRIOR_SD_KW==0.1,'production branch:',[l.strip() for l in inspect.getsource(s).split('\n') if 'identify_slab()' in l or 'self._slab_pair = ' in l]
P('F07','prior_width_0.1_not_0.5',sysid)
# F09-F15
from heatpump_optimizer import currency as cu,grid_fee as gf,topology as tp,tariff as tf,fuse_advisor as fa,legionella as lg,quiet_windows as qw
def cur():
    h=FakeHass({"sensor.px":FakeState("1",unit="EUR/kWh")}); h.config.currency="SEK"; return cu.figure_currency(h,"sensor.px")!="SEK",cu.figure_currency(h,"sensor.px"),cu.figure_currency(h,None)
P('F09','currency_follows_feed',cur)
P('F11','huf_rate_above_10_accepted',lambda:(gf.fee_bound('HUF')>10,gf.fee_bound('HUF'),gf.fee_bound('SEK')))
P('F11','combi_hot_water_edge_from_buffer',lambda:(("buffer_tank","dhw_tank") in tp.layout_edges(tp.TOPOLOGY_NO_VALVE,two_zone=False,wood=False,dhw=True,combi=True),("heat_pump","dhw_tank") in tp.layout_edges(tp.TOPOLOGY_NO_VALVE,two_zone=False,wood=False,dhw=True)))
P('F11','switch_alone_is_on_off',lambda:(not tm.probe_install({K.CONF_HEAT_PUMP_SWITCH_ENTITY:'switch.x'}).can_duty_cycle(),tm.probe_install({}).can_duty_cycle()))
def mode_own():
    from heatpump_optimizer import pump_arbiter as pa
    c=plants._PaCoord(plants._PA_TUYA); s=plants._pa_dhw; r=pa.own(c,s); return r is not s,str(getattr(r,'mode_observed',None)),str(r)[:200]
P('F11','mode_set_by_anyone_is_marked_own',mode_own)
P('F14','fuse_advisor_weekly',lambda:(fa.EVERY==timedelta(days=7),fa.EVERY))
def peak():
    w=datetime(2026,1,10,12,tzinfo=timezone.utc); t=tf.CapacityTariff(); import dataclasses
    tr=next(v for v in vars(tf).values() if isinstance(v,type) and hasattr(v,'threshold_kw'))()
    tr.peaks=[9.0,5.0,4.0]; thr=tr.threshold_kw(t); return thr<8,thr,getattr(t,'peaks_averaged',None)
P('F14','8kW_beside_9kW_peak_still_bills',peak)
def dhwday():
    from heatpump_optimizer import dhw_draws as d; return d.labels_for([(6.0,8.0)])==['06:00-08:00'],d.labels_for([(6.0,8.0)])
P('F14','draw_label_has_no_day_type',dhwday)
def off_frames(): return K.DEFAULT_DHW_IDLE_MIN_TEMP==20.0,K.DEFAULT_DHW_IDLE_MIN_TEMP
P('F14','idle_floor_outside_frames',off_frames)
# tools
def subst():
    import replan; return replan.substantive("-x = 1\n+    x = 1\n"),replan.substantive("-# a\n+# b\n")
P('F49','whitespace_only_change_is_substantive',subst)
def ed():
    import env_drift as e
    u,c='tests/x.md',{'a':['r']}
    r=e.claims_hygiene_verdict(['custom_components/heatpump_optimizer/optimizer.py'],c,{},c,{},'ref',None,frozenset([e.CLAIM_FILE])); r2=e.claims_hygiene_verdict(['custom_components/heatpump_optimizer/optimizer.py'],c,{},c,{},'ref')
    return r is None and r2 is not None,r,str(r2)[:80]
P('F34','byte_identical_inherited_list_passes',ed)
def ed2():
    import env_drift as e; extra=set(e.MAY_DRIFT_ALLOWED)-set(e.SENSITIVE)-set(e.RUNNER_CONDITIONAL_1208)-set(e.RUNNER_CONDITIONAL_1207); return bool(extra),sorted(extra)
P('F34','may_drift_wider_than_listed',ed2)
def ed3():
    import env_drift as e; a="shape: x[*] * -> 'p'"; b="shape: x[*] * -> 'q'"; d,r=e._decide_per_key({"shape: x[*] * -> 'o'":['r']},{a:['r']},{b:['r']},{a:[a]},{b:[b]}); return not r and len(d)==2,d,r
P('F34','shape_lines_rewritten_both_sides_not_refused',ed3)
def rows():
    import inspect; from heatpump_optimizer import price_model as pm; import finite_boundary as fb
    t0=fb._A4_NOW-timedelta(days=1); d=[(t0-timedelta(days=n)).strftime('%a') for n in(1,2,5,6)]; return all(x not in('Sat','Sun') for x in d),t0.date(),d
if '--slow' in sys.argv: P('F37','seed_days_hold_no_weekend',rows)
n=sum(o is True for _,_,o in out); print(f"RESULT contradicted={n} of {len(out)} probes; errors={sum(o is None for *_,o in out)}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
