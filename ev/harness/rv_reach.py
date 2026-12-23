"""REVIEWER's harness (not the finder's), derived from race_steady_pair.py: is a stale kept live half
reachable through the REAL refresh path when only the published prices moved?
ask 1 -> coord._async_update_data() [real reads; only the price HTTP fetch is replaced] fetches new prices and
its scheduled solve is still in the executor -> ask 2, 31 s later, same quarter-hour, user path (limited=True).
RVW=prices|none ; correct identity_monthly_steady_cost_delta is 0."""
import os,sys
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'race_steady_pair.py')).read()
a=s.index("    held_inputs = []"); b=s.index("def main():")
body='''
    from datetime import timedelta
    MOVE=os.environ.get("RVW")=="prices"
    for n in ("_fetch_weather_forecast","_fetch_solar_forecast","_async_learn_price_shape","_actuate_plan"):
        async def _nop(*a,**k): return None
        setattr(coord,n,_nop)
    new=[{**r,"total":round(r["total"]*(1.5 if MOVE and i>=12 else 1.0),4)} for i,r in enumerate(coord._prices)]
    fetch={"rows":coord._prices}
    async def _fetch():
        if armed.get("f") and WIN: infetch.set(); await go.wait()   # the HTTP request is in flight
        coord._prices=fetch["rows"]
    coord._fetch_tibber_prices=_fetch
    held=[]; hold=threading.Event(); hold.set(); solving=threading.Event()
    def hooked(o,i):
        if i.held_start: held.append(i)
        return REAL_OIP(o,i)
    C.optimize_in_process=hooked
    real_ao=C._await_optimize
    armed={"on":False}
    async def inproc(h,fn,*a,**k): return await loop.run_in_executor(pool, fn, *a)
    C._await_process=inproc
    WIN=os.environ.get("WIN")=="fetch"; infetch=asyncio.Event(); go=asyncio.Event()
    async def ao(h,o,i):
        if armed["on"] and not i.held_start:
            armed["on"]=False; solving.set()
            while not hold.is_set(): await asyncio.sleep(0.01)
        return await real_ao(h,o,i)
    C._await_optimize=ao
    coord._skip_solve_once=False
    await coord._async_update_data()
    anchor=coord._optimization_result
    fetch["rows"]=coord._prices
    if WIN:
        fetch["rows"]=new; armed["f"]=True
        cyc=asyncio.ensure_future(coord._async_update_data()); await infetch.wait()
    p1=await coord.async_simulate(dict(OVERRIDES),steady=True)
    print("RESULT ask1_delta",p1.get("monthly_steady_cost_delta"),p1.get("error"))
    st1=C._ctx_of(coord)._current_state
    k1=C.whatif.state_for(coord).live_steady
    dt_util.freeze(golden.START+timedelta(seconds=31))
    if WIN: hold.clear(); armed['on']=True; go.set()
    else:
        fetch["rows"]=new; hold.clear(); armed["on"]=True
        cyc=asyncio.ensure_future(coord._async_update_data())
    for _ in range(3000):
        if solving.is_set() or cyc.done(): break
        await asyncio.sleep(0.01)
    print("RESULT cycle_solving",solving.is_set(),"same_plan",coord._optimization_result is anchor,"hub_state_equal",C._ctx_of(coord)._current_state==st1)
    st2=C._ctx_of(coord)._current_state
    print("state diff",{f:(getattr(st1,f),getattr(st2,f)) for f in vars(st1) if getattr(st1,f)!=getattr(st2,f)})
    held.clear()
    p2=await coord.async_simulate(dict(OVERRIDES),steady=True)
    print("RESULT held_solves",len(held),"ask2_delta",p2.get("monthly_steady_cost_delta"),"rate_limited",p2.get("rate_limited"),p2.get("error"))
    hold.set()
    try: await cyc
    except Exception as e: print("cycle",repr(e)[:200])
    pool.shutdown(wait=True)

'''
s=s[:a]+body+s[b:]
s=s.replace('hass, coord = AS["build"]("max")','_m=AS["max_cfg"]; AS["max_cfg"]=lambda: {**_m(), **({"ecl110_enabled": False} if os.environ.get("ECL")=="off" else {})}; hass, coord = AS["build"]("max")')
exec(compile(s,os.path.abspath(__file__),'exec'))
