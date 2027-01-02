"""The real worker process: a room run is under way when a live solve is due. Seconds until the live plan is in hand, against an idle
warm worker, and against the same wait when a price tile is the one under way (which does not give way)."""
import sys, pathlib, asyncio, time
R=pathlib.Path(sys.argv[1]); sys.path[:0]=[str(R/p) for p in ("tests/hastub","custom_components","tests")]
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import room_plant as rp
from heatpump_optimizer import coordinator as co, room_alloc as ra, solve_gate as sg
from heatpump_optimizer.coordinator import _await_process, optimize_in_process
opt,inp=rp.chosen((21.,16.,21.),sun=(.3,4.,.3),hours=24.,minutes=15.)
ask=ra.Ask(np.full(96,.5),None,(ra.Thermostat(None),)*3,None)
pool=ThreadPoolExecutor(4)
class Hass:
    def async_add_executor_job(self,f,*a): return asyncio.get_running_loop().run_in_executor(pool,f,*a)
async def live(h):
    b=time.monotonic(); r=await _await_process(h,optimize_in_process,opt,inp); return time.monotonic()-b,r
async def main():
    h=Hass(); class_=type("O",(),{}); o=class_(); g=sg.gate_for(o); o2=class_(); g2=sg.gate_for(o2)
    await live(h); warm,r0=await live(h)
    b=time.monotonic(); await _await_process(h,ra.plan_rooms,opt,inp,ask); whole=time.monotonic()-b
    rows=[]
    for _ in range(3):
        job=asyncio.ensure_future(sg.until_asked(g,_await_process(h,ra.plan_rooms,opt,inp,ask))); await asyncio.sleep(1.5)
        assert not job.done(); b=time.monotonic(); assert sg.begin_solve(g2); t,r=await live(h); rows.append(time.monotonic()-b); sg.end_solve(g2,"auto")
        assert await job is None and list(r.power_schedule)==list(r0.power_schedule)
    print(f"warm live {warm:.2f} s, whole room run {whole:.2f} s, live solve asked during a room run {[round(x,2) for x in rows]} s; fallbacks {g.worker_fallbacks} {g2.worker_fallbacks}")
    # the other way: a job of the other entry that is not a solve and has no gate (away's recovery, the experiment's step)
    job=asyncio.ensure_future(sg.until_asked(g,_await_process(h,ra.plan_rooms,opt,inp,ask))); await asyncio.sleep(.5)
    b=time.monotonic(); await co._await_off_loop(h,abs,-1); print(f"another entry's small off-loop job waits {time.monotonic()-b:.2f} s behind the run"); await job
    co._shutdown_process_pool()
if __name__=="__main__": asyncio.run(main())
