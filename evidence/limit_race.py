import sys, asyncio, time, os, threading
sys.path[:0]=["tests/hastub","custom_components"]
from heatpump_optimizer import solve_gate as g, coordinator as C
class Co: pass
async def once(offset):
    """The what-if's limit expires; a request comes `offset` loop turns after the limit's callback ran."""
    co=Co(); gate=g.gate_for(co); out=[]
    async def wait(_r=None): await asyncio.get_running_loop().create_future()
    co._maybe_run_fuse_advisor=wait; co._maybe_refresh_price_tile=wait
    async def step(f,_m): return await f()
    async def pub(): return None
    task=asyncio.create_task(g.async_what_if(gate,((wait,'%s'),(wait,'%s')),pub,step,0.02/60))
    while gate.what_if is None: await asyncio.sleep(0)
    t=gate.what_if
    while not t.expired(): await asyncio.sleep(0)
    for _ in range(offset): await asyncio.sleep(0)
    held=gate.what_if is not None
    try: g.absorb_request(gate,True); r="taken"
    except Exception as e: r=f"{type(e).__name__}: {e}"
    await task
    return offset,"timeout still held" if held else "let go",r,"trailing",gate.trailing
async def ask_during():
    co=Co(); gate=g.gate_for(co)
    async def wait(_r=None): await asyncio.get_running_loop().create_future()
    co._maybe_run_fuse_advisor=wait; co._maybe_refresh_price_tile=wait
    async def step(f,_m): return await f()
    async def pub(): return None
    task=asyncio.create_task(g.async_what_if(gate,((wait,'%s'),(wait,'%s')),pub,step,1.0))
    while gate.what_if is None: await asyncio.sleep(0)
    a=g.absorb_request(gate,True); b=g.absorb_request(gate,True); used=await task
    return "two requests",a,b,gate.trailing,"used less than 10 s",used<10
print([asyncio.run(once(i)) for i in range(4)]); print(asyncio.run(ask_during()))
# (2) a cancelled job's worker, then the next job, on the real pipe and worker
class H:
    data={}
    def async_add_executor_job(self,f,*a): return asyncio.get_running_loop().run_in_executor(None,f,*a)
async def two():
    h=H(); pids=[]
    for i in range(3):
        first=await C._await_process(h,os.getpid)
        try:
            async with asyncio.timeout(0.3): await C._await_process(h,time.sleep,60)
            print("no timeout?")
        except TimeoutError: pass
        nxt=await C._await_process(h,os.getpid); pids.append((first,nxt,first!=nxt))
    return pids
print("worker before, after a cancelled job, fresh:",[p[2] for p in asyncio.run(two())])
C._shutdown_process_pool()
