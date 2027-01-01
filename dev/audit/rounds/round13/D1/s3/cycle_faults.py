#!/usr/bin/env python3
"""D1-s3 cycle_faults: WARNING-or-above records a PERSISTING outside fault costs per update cycle.

Metric: records at levelno>=WARNING from the integration's loggers, per call site, over N
consecutive `_async_update_data` cycles 30 min apart while one fault holds from cycle 1
(first cycle and any one-off transition included). A latched site logs 1; an unlatched one N.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/cycle_faults.py [--arm A] [--cycles 6]
Perturbation: --latch (the unlatched warnings go through log_latch.log_held, in memory): each goes to 1.
Null: --healthy (services answer): 0.
Expected, 6 cycles: circulation.command 6 per pump; grid_fee.from_config 7 with grid_fee_rules unparsable; exact.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux cloud container, 4 cpu.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k,"1")
import argparse, asyncio, collections, logging, sys, time
from datetime import datetime, timedelta, timezone
sys.path[:0]=["tests","custom_components","tests/hastub"]
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from homeassistant.exceptions import HomeAssistantError
from heatpump_optimizer import const, coordinator as cm

ap=argparse.ArgumentParser(); ap.add_argument("--arm",default="services"); ap.add_argument("--cycles",type=int,default=6)
ap.add_argument("--healthy",action="store_true"); ap.add_argument("--latch",action="store_true"); ap.add_argument("--extra",default="{}"); ap.add_argument("--v",action="store_true")
a=ap.parse_args()
if a.latch:  # perturbation: the same two warnings through log_latch.log_held, in memory
    from heatpump_optimizer import circulation, grid_fee, log_latch
    class Own: pass
    class Lat:
        def __init__(s,real,own): s.r,s.o=real,own
        def __getattr__(s,n): return getattr(s.r,n)
        def warning(s,m,*x,**k): log_latch.log_held(s.o,m+str(x[:1]),True,m,*x)
    circulation._LOGGER=Lat(circulation._LOGGER,Own()); grid_fee._LOGGER=Lat(grid_fee._LOGGER,Own())
class Cap(logging.Handler):
    def __init__(s): super().__init__(); s.r=[]; s.c=0
    def emit(s,r): s.r.append((s.c,r.levelno,f"{r.module}.{r.funcName}:{r.lineno}",r.getMessage()[:150], str(r.exc_info[1])[:120] if r.exc_info else ""))
cap=Cap(); lg=logging.getLogger(); lg.addHandler(cap); lg.setLevel(logging.DEBUG)
T0=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
def feed(hass,now):
    for e,v in STATES.items():
        hass.states.set(e,FakeState(v,last_updated=now))
STATES={"sensor.indoor":"19.0","sensor.outdoor":"-3.0","sensor.power":"1200","sensor.tank":"45","switch.space_pump":"off","switch.dhw_pump":"off","switch.hp":"on","number.freq":"40","number.curve":"30"}
cfg={const.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",const.CONF_DHW_TANK_VOLUME:180.0}
cfg.update(eval(a.extra,{"const":const}))
async def main():
    hass=FakeHass()
    async def call(d,s,data=None,**k):
        hass.services.calls.append((d,s,data))
        if not a.healthy: raise HomeAssistantError("injected: device offline")
    hass.services.async_call=call
    entry=FakeEntry(data=cfg); coord=cm.HeatPumpOptimizerCoordinator(hass,entry); entry.runtime_data=coord
    for c in range(a.cycles):
        now=T0+timedelta(minutes=30*c); dt_util.freeze(now) if not hasattr(dt_util.freeze,"__enter__") else None
        feed(hass,now); cap.c=c
        base=now.replace(minute=0)
        coord._prices=[{"total":round(0.6+0.5*(h%12)/12,4),"starts_at":(base+timedelta(hours=h)).isoformat(),"level":"NORMAL"} for h in range(48)]
        t=time.time()
        try: coord.data=await coord._async_update_data(); ok="ok"
        except Exception as e: ok=f"{type(e).__name__}: {e}"[:160]
        print(f"cycle {c} {ok} {time.time()-t:.1f}s calls={len(hass.services.calls)}",flush=True)
    print({x[:2] for x in hass.services.calls})
asyncio.run(main())
W=collections.Counter(s for _,l,s,_,_ in cap.r if l>=logging.WARNING)
for s,n in W.most_common():
    print(f"RESULT warn[{s}]={n} records/{a.cycles}cycles  e.g. {next(m for _,l,t,m,_ in cap.r if t==s and l>=30)}")
if a.v:
    for c,l,s,m,e in cap.r:
        if l<30: print(" ",c,l,s,m,e)
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
import time as _t, resource as _r
print(f"RESULT thread_factor={_t.process_time()/max(_t.thread_time(),1e-9):.3f}"); print(f"RESULT swapins={_r.getrusage(_r.RUSAGE_SELF).ru_nswap}")
