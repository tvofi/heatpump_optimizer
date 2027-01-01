#!/usr/bin/env python3
"""Finding D14-s1-72. Own measure on a REAL coordinator (built from an entry config, not hand-made LearningPorts), on a real asyncio loop.
Metric A: simulate_step calls on the loop thread during one _record_accuracy pass, by caller. Metric B: milliseconds the loop is held by coupling_sample, its share of the pass, and the same for the longest admissible span.
Run (repo root): PYTHONPATH=tests/hastub:tests python3 $HOME/verify-D14-1/v_p10.py
Nulls: separate tanks; joined tanks without the wood reading."""
import os
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import sys; sys.path[:0]=[os.getcwd(),os.getcwd()+'/tests']
import asyncio,threading,time,statistics as st,collections as C
from unittest import mock
from datetime import timedelta
from harness import FakeHass,FakeEntry
from custom_components.heatpump_optimizer import coordinator as co,flow_lift as fl,const as c,learning_freeze as lf
from custom_components.heatpump_optimizer.thermal_model import ThermalModel
from homeassistant.util import dt as dt_util
CFG={c.CONF_TOPOLOGY_LAYOUT:"two_tank_4way",c.CONF_TWO_ZONE_MODE:"on",c.CONF_MIXING_VALVE_MODE:"manual",c.CONF_WOOD_FURNACE_ENABLED:True,
c.CONF_WOOD_TANK_TOP_ENTITY:"sensor.w",c.CONF_BUFFER_TANK_VOLUME:300.0,c.CONF_DHW_ENABLED:True,c.CONF_BUFFER_TANK_TEMP_ENTITY:"sensor.b",
c.CONF_POWER_ENTITY:"sensor.p",c.CONF_OUTDOOR_TEMP_ENTITY:"sensor.o",c.CONF_TANK_COUPLING:c.TANK_COUPLING_JOINED,c.CONF_PUMP_INLET:c.PUMP_INLET_JOINING_PIPE}
async def arm(name,extra=None,wood=True,gap=0.5,freeze=True):
    hass=FakeHass({}); k=co.HeatPumpOptimizerCoordinator(hass,FakeEntry(data={**CFG,**(extra or {})}))
    me=threading.get_ident(); hits=C.Counter(); held=[]
    L=k._learned; s=k._ctx._current_state; now=dt_util.now()
    s.buffer_tank_temperature,s.outdoor_temperature=35.0,0.0; s.wood_tank_temperature=38.0 if wood else None
    L.flow_bias.last_supply_c=48.0; k._measured_power=3.0; L.flow_bias.heat_output_kw=9.0
    orig=ThermalModel.simulate_step; oc=fl.coupling_sample; passes=[]
    def spy(self,*a,**kw):
        if threading.get_ident()==me: hits[sys._getframe(1).f_code.co_name]+=1
        return orig(self,*a,**kw)
    def timed(*a):
        t=time.perf_counter(); r=oc(*a); held.append((time.perf_counter()-t)*1e3); return r
    facts=mock.patch.object(co,'_freeze_facts',lambda _c,_s=None:lf.Facts()) if freeze else mock.patch.object(co,'PAIR_MAX_H',co.PAIR_MAX_H)
    N=40
    with mock.patch.object(ThermalModel,'simulate_step',spy),mock.patch.object(fl,'coupling_sample',timed),facts:
        for i in range(N):
            L.flow_bias.coupling._anchor=(now.timestamp()-gap*3600,37.0) if wood else None
            k._pending_prediction={'when':dt_util.now()-timedelta(hours=gap),'split':(3.0,0.0)}
            t=time.perf_counter(); await co._best_effort_cycle_step(k._record_accuracy,"SKIPPED %s"); passes.append((time.perf_counter()-t)*1e3)
    print(f"RESULT {name} loop_calls_per_pass={sum(hits.values())/N:.2f} by={dict(hits)} samples={len(L.flow_bias.coupling.samples)}"
      f" coupling_ms_median={st.median(held) if held else 0:.3f} max={max(held,default=0):.3f} pass_ms_median={st.median(passes):.3f}")
async def main():
    await arm('joined'); await arm('joined_gap1h',gap=1.0); await arm('joined_unmocked_gates',freeze=False)
    await arm('separate',{c.CONF_TANK_COUPLING:c.TANK_COUPLING_SEPARATE}); await arm('joined_no_wood_reading',wood=False)
t,p=time.thread_time(),time.process_time(); asyncio.run(main())
print('RESULT thread_factor=%.3f'%((time.process_time()-p)/(time.thread_time()-t))); print('RESULT load1=%.2f'%os.getloadavg()[0])
