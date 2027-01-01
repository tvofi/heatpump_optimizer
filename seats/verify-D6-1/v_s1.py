#!/usr/bin/env python3
"""D6-s1-01, -02, -04, -05: my own drives of production for a part of each document's contradicted statements.
Metric, per RESULT: the delivered value over a sweep (not one point), compared with what the sentence says.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-1/v_s1.py      Counts, exact."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v,'1')
import asyncio, dataclasses, json, sys, time
sys.path[:0]=['tests','custom_components']
from types import SimpleNamespace as NS
import numpy as np
from harness import FakeEntry, FakeHass
from heatpump_optimizer import config_flow as cf, const, currency, disinfection, grid_fee, inputs, zone_answers
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalParameters as TP, ThermalModel, ThermalState, WeatherSeries, InstallCapability, duty_cycle_realizable
def out(n,v,u=''): print(f'RESULT {n}={v} {u}',flush=True)
def s101():
    c=EntryConfig.from_mapping({}); n=[f for f in dir(c) if f.endswith('learning_enabled')]
    out('learner_switches_off_by_default', [x for x in n if getattr(c,x) is False]); out('learner_switches_on_by_default',[x for x in n if getattr(c,x) is True])
    sw=[(s,l) for s in range(45,71,5) for l in (55,60,65,70) if float(TP(dhw_enabled=True,dhw_setpoint=float(s),dhw_legionella_temp=float(l)).dhw_cycle_temp)>l]
    out('setpoint_x_chosen_pairs_where_cycle_writes_above_chosen', f'{len(sw)} of 24', str(sw))
    out('same_pairs_with_setpoint_not_above_chosen', sum(s<=l for s,l in sw), '(control: 0)')
    en=json.load(open('custom_components/heatpump_optimizer/translations/en.json')); t=json.dumps(en).lower()
    for k in ('the pump return and the floor loop return are the same sensor','the floor return sensor reads far warmer than any floor loop'): out('anywhere_in_en_json', t.count(k), k)
    def until_on(fail_first):
        calls=[];st={'v':'off'}
        async def svc(d,s,data,blocking=True):
            calls.append(s)
            if len(calls)<=fail_first: raise RuntimeError('refused')
            st['v']='on'
        w=disinfection.DisinfectionSwitch({const.CONF_DHW_DISINFECTION_SWITCH_ENTITY:'switch.d','dhw_disinfection_mode':const.FREQ_MODE_CONTROL},svc,lambda e:st['v'])
        async def go():
            for i in range(1,31):
                await w.turn_on(dhw_blocked=False)
                if st['v']=='on': return i
            return None
        return asyncio.run(go()),len(calls)
    for f in (0,1,2,3): out(f'switch_on_after_{f}_refusals', until_on(f), '(update that got it on in 30, calls made)')
def s102():
    b={c:float(grid_fee.fee_bound(c)) for c in sorted(currency._UNITS_PER_SEK)}; out('currencies_whose_fee_limit_is_not_10', {k:v for k,v in b.items() if v!=10.0})
    rows={}
    for combo in ({'heat_pump_switch_entity':'switch.hp'},{'heat_pump_switch_entity':'switch.hp','heat_pump_setpoint_entity':'number.s'},{}): rows['+'.join(combo) or 'nothing mapped']='modulating' if duty_cycle_realizable(combo) else 'on/off'
    out('automatic_reads_the_pump_as', rows)
    out('room_source_age_limit_reporting_on_change', {k:inputs.max_age_for(getattr(const,k),1.0,on_change=True) for k in ('CONF_ROOM_SOURCE_A_SURFACE_ENTITY','CONF_ROOM_SOURCE_A_POWER_ENTITY')}, 'min')
    def rise(**kw):
        m=ThermalModel(TP.from_config({'two_zone_mode':'on',**kw})); s=m.simulate_step(ThermalState(),0.,0.,solar_radiation=800.,dt_hours=3.); d=m.simulate_step(ThermalState(),0.,0.,solar_radiation=0.,dt_hours=3.)
        u=s.upper_floor_temperature-d.upper_floor_temperature; l=s.lower_floor_temperature-d.lower_floor_temperature; return round(u/(u+l),4)
    out('upper_share_of_solar_rise_over_area_ratio', [rise(upper_floor_area_ratio=r) for r in (.1,.3,.5,.7,.9)]); out('control_over_solar_upper_fraction', [rise(solar_upper_fraction=r) for r in (.1,.5,.9)])
    def drop(l):
        p=TP.from_config({'dhw_enabled':True,'combi_store':'tank_in_tank','mixing_valve_mode':'manual','buffer_tank_volume':400.,'dhw_tank_volume':200.,'combi_potable_volume_l':l})
        t=ThermalModel(p).simulate_trajectory(ThermalState(buffer_tank_temperature=50.,dhw_temperature=50.),np.zeros(48),WeatherSeries(outdoor_temps=np.zeros(48)),dt_hours=.25)
        return [round(float(np.asarray(x)[-1]),4) for x in t if x is not None and np.asarray(x).ndim==1 and len(np.asarray(x))>1]
    a,c=drop(0.),drop(300.); out('end_state_unchanged_by_potable_litres', a==c, f'{a}')
    from heatpump_optimizer import debugger
    out('trace_text_kept', [w for w in ('unavailable','unknown','on','heat','my free text') if debugger.trace_cell('sensor.tank',w)==w])
def s104():
    def ok(n):
        try: zone_answers.suggested_answers([{'label':f'z{i}','emitter':'none','rooms':[],'floor_area':10,'comfort_day':20} for i in range(n)],{}); return True
        except ValueError as e: return '1 to' not in str(e)
        except Exception: return True
    out('largest_zone_group_count_accepted', max(n for n in range(1,41) if ok(n)))
def s105():
    for two in (False,True):
        e=[]
        for r in (0.,.3,1.):
            p=TP(two_zone_enabled=two,mixing_valve_mode='none',buffer_tank_volume=500.,buffer_cooling_rate=r)
            e.append(round(float(ThermalModel(p).simulate_trajectory(ThermalState(buffer_tank_temperature=45.),np.full(48,1.5),WeatherSeries(outdoor_temps=np.zeros(48)),dt_hours=.25)[4][-1]),3))
        out(f'buffer_C_after_12h_at_cooling_0_0.3_1_two_zone_{two}', e)
for f in (s101,s102,s104,s105):
    try: f()
    except Exception as e: import traceback; traceback.print_exc(); print('FAILED',f.__name__,repr(e)[:300])
out('thread_factor',round(time.process_time()/max(time.thread_time(),1e-9),2)); out('load1',os.getloadavg()[0])
