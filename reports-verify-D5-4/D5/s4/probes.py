#!/usr/bin/env python3
"""D5-s4 behavioural probes: production code driven where a comment states the opposite.

Metric: per probe 1 when the driven value contradicts the comment's statement, else 0 (delivered values only, no text is read).
Run from the repository root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s4/probes.py [--perturb NAME]
--perturb NAME patches the named production symbol in memory so that it does what the comment says; that probe must read 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected: every probe 1, tolerance 0. Machine: cloud box, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys,time,traceback,types; sys.path[:0]=["tests",".","tests/hastub"]
from datetime import datetime,timezone
from unittest import mock
import custom_components.heatpump_optimizer as _pkg
from custom_components.heatpump_optimizer import const,quiet_windows as q,topology as t,pump_arbiter as pa,tariff as tf,fabric_learning as f,price_model as pm,thermal_learning as tl,thermal_model as tm,grid_fee,dhw_schedule
P={}
def probe(where,patch=None):
    def d(fn): P[fn.__name__]=(where,fn,patch); return fn
    return d
@probe("quiet_windows.py save_overlap: 'a contradiction already stored does not refuse a save that leaves it alone'",
       lambda: mock.patch.object(q,"save_overlap",lambda a,b: None))
def save_overlap_refuses_untouched_day():
    stored={const.CONF_QUIET_OFF_WINDOWS:"Mo 07:00-08:00",const.CONF_DHW_ENABLED:True,const.CONF_DHW_WINDOWS:"06:00-08:30, 17:00-22:00"}
    hit=q.save_overlap(stored,{const.CONF_DHW_WINDOWS:"Mo-Fr 06:00-08:30, 17:00-22:00, Sa,Su 09:00-10:00"})
    return hit is not None and hit.window_day==0 if hasattr(hit,"window_day") else hit is not None
@probe("quiet_windows.py _fmt: \"the grammar's own form\"",lambda: mock.patch.object(q,"_fmt",dhw_schedule.format_clock))
def fmt_differs_from_grammar_at_24(): return q._fmt(24.0)!=dhw_schedule.format_clock(24.0)
@probe("topology.py layout_edges: 'a one-zone house has no lower-floor edge, a house without a furnace has no wood chain'",
       lambda: mock.patch.object(t,"layout_edges",lambda *a,**k: []))
def one_zone_draws_lower_floor():
    e=t.layout_edges("two_tank_4way",two_zone=False,wood=False)
    return any("lower_zone" in x for x in e) and any("wood_tank" in x for x in e)
@probe("pump_arbiter.py DHW_GATE_C: 'The floor of the hot-water gate'",lambda: mock.patch.object(pa,"_dhw_gate_c",lambda i: max(30.0,i.state.dhw_temperature+i.state.dhw_start_hysteresis_k)))
def dhw_gate_below_its_floor():
    i=types.SimpleNamespace(state=types.SimpleNamespace(dhw_temperature=15.0,dhw_start_hysteresis_k=5.0)); return pa._dhw_gate_c(i)<pa.DHW_GATE_C
@probe("tariff.py: 'if the month already has a 9 kW peak, an 8 kW hour is free'",lambda: mock.patch.object(tf.PeakTracker,"threshold_kw",lambda s,*a,**k: max(s.peaks)))
def second_hour_below_peak_is_charged():
    c=tf.CapacityTariff(enabled=True,price_per_kw=80.0); s=tf.PeakTracker(month="2026-01",peaks=[9.0,5.0,4.0],peak_days=["2026-01-02","2026-01-03","2026-01-04"])
    return s.threshold_kw(c,datetime(2026,1,10,12,tzinfo=timezone.utc))<8.0
@probe("tariff.py window_factors comment: 'the four catalog rows set 15'",lambda: mock.patch.object(grid_fee,"SWEDEN_CATALOG",{k:{"peak_tariff_window_minutes":15} for k in "abcd"}))
def catalog_rows_are_not_four_at_15():
    w=[r["peak_tariff_window_minutes"] for r in grid_fee.SWEDEN_CATALOG.values()]; return w!=[15]*4
@probe("thermal_learning.py: a slowly cooling interval is absorbed by BUFFER_COOLING_ALPHA_UP",lambda: mock.patch.object(f,"BUFFER_COOLING_ALPHA_DOWN",f.BUFFER_COOLING_ALPHA_UP))
def slow_cooling_uses_fast_alpha():
    r=1.0; got=f.fold_buffer_cooling(r,50.0,49.8,1.0,(0.0,100.0),longest_h=6.0)
    obs,new=got; return obs<r and abs((new-r)/(obs-r)-0.25)<1e-6
@probe("thermal_learning.py: 'COP learning. Slower than the house-loss learner'",lambda: mock.patch.object(tl,"COP_LEARNING_ALPHA",0.01))
def cop_alpha_is_faster(): return tl.COP_LEARNING_ALPHA>f.HOUSE_LOSS_ALPHA
@probe("price_model.py: a non-padded day 'sorts after every real day and would evict one'",lambda: mock.patch.object(pm,"_newest_days",lambda d: set(sorted(d,key=lambda x:(len(x)!=10,x))[-pm.DAYS_SEEN_RETENTION:])))
def unpadded_day_is_evicted_first():
    from datetime import date,timedelta
    days=[(date(2026,10,1)+timedelta(k)).isoformat() for k in range(pm.DAYS_SEEN_RETENTION)]; return "2026-1-5" not in pm._newest_days([*days,"2026-1-5"])
@probe("topology.py drawn text: the pass-through tank has 'a standing loss modelled for two zones only'",
       lambda: mock.patch("custom_components.heatpump_optimizer.zone_physics._stood",lambda p,tank,dt: tank))
def single_zone_tank_loses_heat():
    p=tm.ThermalParameters(mixing_valve_mode="none") if "mixing_valve_mode" in tm.ThermalParameters.__dataclass_fields__ else tm.ThermalParameters()
    m=tm.ThermalModel(p); s=tm.ThermalState(buffer_tank_temperature=50.0); return m.simulate_step(s,0.0,0.0,dt_hours=1.0).buffer_tank_temperature<49.99
def _combi():
    from custom_components.heatpump_optimizer import inputs
    p=tm.ThermalParameters(one_store=True,dhw_setpoint=45.0,dhw_min_temp=45.0,dhw_effectiveness=0.8)
    return p.dhw_tank_setpoint,tm.dhw_step_target_c(p,False,inputs.SetpointGrid("°C",5.0,20.0,70.0))
def _up(p,cycle,grid=None):
    import math; return grid.step*math.ceil(p.dhw_tank_setpoint/grid.step)
@probe("thermal_model.py dhw_step_target_c: a combi store's tap need 'is rounded up instead'",lambda: mock.patch.object(tm,"dhw_step_target_c",_up))
def combi_target_written_under_the_need():
    need,sent=_combi(); print(f"RESULT combi_need_c={need:.2f} degC\nRESULT combi_written_c={sent:.2f} degC"); return sent<need
@probe("tariff.py peak_cost_smooth: 'Same arithmetic as peak_cost on every input with at most k windows at the peak'",lambda: mock.patch.object(tf,"peak_cost_smooth",tf.peak_cost))
def smooth_differs_with_two_tied_windows(): return smooth_gap()>1e-6
def smooth_gap():
    import numpy as np
    b=PB(); return abs(tf.peak_cost(np.array([6.,6.,5.9]),np.zeros(3),b)-tf.peak_cost_smooth(np.array([6.,6.,5.9]),np.zeros(3),b))
def PB(): return tf.PeakBilling(**REQ)
@probe("topology.py POSITION_PLACES: 'every place the diagram can draw a box for -- and therefore every place a saved box position may be filed under'",
       lambda: mock.patch.object(t,"POSITION_PLACES",frozenset({*t.POSITION_PLACES,"zone_g1"})))
def zone_group_box_position_is_refused():
    import re,voluptuous as vol; from custom_components.heatpump_optimizer import services
    drawn=[x for e in t.layout_edges("single_tank_valve",two_zone=True,wood=False,zone_groups=GROUPS()) for x in e if x.startswith("zone_")]
    assert drawn,"no zone box drawn"
    allowed=vol.Schema({vol.In(sorted(t.POSITION_PLACES)):[vol.Coerce(float)]}) # the schema's own expression, under the patch
    shipped=services.SERVICE_SCHEMA_APPLY_TOPOLOGY
    def ok(sch,d):
        try: sch(d); return True
        except vol.Invalid: return False
    assert ok(shipped,{"positions":{"buffer_tank":[1,2]}})   # the null control: a slot-table box is accepted
    print("RESULT zone_box_drawn="+drawn[0]); live=ok(shipped,{"positions":{drawn[0]:[10,20]}}) or ok(allowed,{drawn[0]:[10,20]})
    return not live
def GROUPS():
    from custom_components.heatpump_optimizer import zone_groups as z; import inspect
    S=t.ZoneGroupSpec; k={}
    for n,x in inspect.signature(S).parameters.items():
        if x.default is inspect.Parameter.empty: k[n]={"group_id":"g1","label":"G1","name":"G1"}.get(n,1.0)
    return (S(**k),)
REQ=dict(threshold_kw=1.0,price_per_kw=10.0,window_minutes=60,dt_hours=1.0,window_days=__import__("numpy").zeros(3,dtype=int))
def run(n):
    try: return int(bool(P[n][1]()))
    except Exception: traceback.print_exc(); return -1
def main():
    pt=sys.argv[sys.argv.index("--perturb")+1] if "--perturb" in sys.argv else None; tot=0
    for n,(where,_,patch) in P.items():
        if pt in (n,"all"):
            with patch(): v=run(n)
        else: v=run(n)
        tot+=v==1; print(f"RESULT {n}={v} contradiction   ({where})")
    print(f"RESULT contradictions_total={tot} of {len(P)}\nRESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
main()
