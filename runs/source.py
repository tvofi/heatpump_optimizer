"""A limit's source on the real coordinator's own cycles (reads, solve, landing, trailing refresh), on a clock in which a solve takes SOLVE minutes.
Counts solves, minutes the plan's step drew over the limit as it stood, and how long after a lift the pump stayed held.
Run: PYTHONPATH=tests/hastub python3 source.py REPO CASE"""
import sys, asyncio, logging, random
from datetime import timedelta
REPO,CASE=sys.argv[1:3]
sys.path[:0]=[f"{REPO}/{d}" for d in ("tests","tests/hastub","custom_components")]
logging.disable(logging.CRITICAL)
from unittest import mock
from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, solve_gate
ON={"compressor_modulation":"on_off","heat_pump_min_power":3.0,"heat_pump_max_power":3.0}
MOD={"compressor_modulation":"modulating","heat_pump_min_power":1.0,"heat_pump_max_power":5.0}
STEP=10
# case: pump, interval min, solve s, span s, source(t) -> kW or None (unavailable), restart at s
C={
 "once_low":(ON,30,60,5400,lambda t:0 if t>=900 else 5,None),
 "once_low_then_lift":(ON,30,60,7200,lambda t:0 if 900<=t<2700 else 5,None),
 "dips":(ON,30,60,7200,lambda t:0 if t%600<60 else 5,None),
 "dips_120":(ON,120,60,18000,lambda t:0 if 600<=t<660 or 1200<=t<1260 or 6900<=t<6960 else 5,None),
 "swing_modulating":(MOD,30,60,7200,lambda t:[1.5,4.0][t//300%2],None),
 "dies_low":(ON,30,60,7200,lambda t:5 if t<900 else 0 if t<1500 else None,None),
 "dies_and_returns":(ON,30,60,7200,lambda t:None if t//120%2 else 0,None),
 "restart_low":(ON,30,60,5400,lambda t:0 if 300<=t else 5,1500),
 "restart_source_late":(ON,30,60,5400,lambda t:5 if t<300 else None if 1500<=t<1800 else 0,1500),
 "slow_once":(ON,15,1200,9000,lambda t:0 if t>=2000 else 5,None),
 "slow_swing":(ON,15,1200,9000,lambda t:0 if t//300%2 else 5,None),
 "slow_low_lift":(ON,15,1200,9000,lambda t:0 if 2000<=t<5000 else 5,None),
}
pump,interval,SOLVE,SPAN,source,restart=C[CASE]
async def main():
    lag=[]
    def build(tag,hass0=None):
        hass,entry,c=make("src"+CASE+tag,{**pump,"power_limit_entity":"input_number.limit","optimization_interval":interval})
        entry.async_create_background_task=lambda h,j,name=None,**k:(jobs.append(name),j.close())
        hass.states.set("sensor.indoor",FakeState("19.3")); return hass,c
    jobs=[]
    async def solve(_h,o,i): return cm.optimize_in_process(o,i)
    def put(h,kw): h.states.set("input_number.limit",FakeState("unavailable" if kw is None else str(kw),attributes={"unit_of_measurement":"kW"}))
    dt_util.freeze(NOW); hass,c=build("a"); put(hass,source(0))
    n=0; over=0; held_free=0; last=object(); due=0; solving_until=None; runs=[]; started=0; pending=None
    with mock.patch.object(cm,"_await_optimize",solve):
        for t in range(0,SPAN,STEP):
            now=NOW+timedelta(seconds=t); dt_util.freeze(now); kw=source(t)
            if restart==t:
                hass,c=build("b"); due=t; solving_until=None; pending=None; last=object(); jobs.clear()
            moved=kw!=last; last=kw; put(hass,kw)
            gate=solve_gate.gate_for(c)
            if moved:
                for ids,cb in hass.state_listeners:
                    if "input_number.limit" in ids: cb(None)
            want=any("refresh" in (x or "") for x in jobs); jobs.clear()
            if solving_until is not None and t>=solving_until:
                # the solve asked at ``started`` lands now: it was built from that instant's record
                gate.solving=False; rec=pending; pending=None; solving_until=None
                real=c._pipeline.reads.build_record if hasattr(c._pipeline,"reads") else None
                res=cm.optimize_in_process(cm.HeatPumpOptimizer(cm.ThermalModel(rec.params),rec.config),rec.inputs)
                c._optimization_result=res
                if c._ctx.power_limit.landed(): want=True
            if gate.solving and want: gate.trailing=True; want=False
            if solving_until is None and (want or t>=due or gate.trailing):
                gate.trailing=False; n+=1; runs.append(t); started=t; due=t+60*interval
                pending=c._solve_record(cm.plan_step_start(now),c._forecast_arrays(now)); gate.solving=True; solving_until=t+SOLVE
            p=c._optimization_result
            if p is not None and p.timestamps:
                k=max((i for i,s in enumerate(p.timestamps) if s<=now),default=0)
                low=pump["heat_pump_min_power"]; lim=99 if kw is None else 0 if kw<low else kw
                over+=STEP/60*(p.power_schedule[k]>lim+.11); held_free+=STEP/60*(lim>=pump["heat_pump_max_power"] and p.outside_kw is not None and p.outside_kw<low)
    print(f"SOURCE {CASE}: {n} solves in {SPAN/3600:.1f} h ({SPAN//(60*interval)} due); {over:.0f} min drawn over the limit as it stood; {held_free:.0f} min held with no limit standing; asked at s {runs[:14]}",flush=True)
asyncio.run(main())
