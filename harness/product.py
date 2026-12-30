"""Step 2 and 5: engine entries of one plan and of one coordinator cycle, by caller, with the time inside each entry.
usage: product.py plan|cycle <plant> [repeats]   (run from the root of the tree under test, PYTHONPATH=tests/hastub)"""
import sys, time, collections, json, asyncio
A=sys.argv[:]; sys.argv=[A[0]]
import plants, os
import stress
tm=plants.tm; import heatpump_optimizer.optimizer as opt
mode, name = A[1], A[2]; reps=int(A[3]) if len(A)>3 else 2
two, dhw, cfg = plants.config(name)
N=collections.Counter(); T=collections.Counter(); depth=[0]
def hook(attr):
    f=getattr(tm.ThermalModel, attr)
    def w(self,*a,**k):
        if depth[0]: return f(self,*a,**k)
        fr=sys._getframe(1); q=fr.f_code.co_name
        key=f"{attr.replace('simulate_','')} < {os.path.basename(fr.f_code.co_filename)[:-3]}.{q}"
        depth[0]=1; t=time.perf_counter()
        try: return f(self,*a,**k)
        finally: T[key]+=time.perf_counter()-t; N[key]+=1; depth[0]=0
    setattr(tm.ThermalModel, attr, w)
HOOKS=("simulate_step","simulate_trajectory","simulate_trajectory_batch","simulate_trajectory_with_dhw")
def out(tag, cpu, extra=""):
    print(json.dumps(dict(plant=name, run=tag, cpu_s=round(cpu,4), extra=extra, calls=dict(N), ms={k:round(v*1e3,2) for k,v in T.items()})), flush=True)
if mode=="plan":
    for r in range(2*reps):
        hooked = r>=reps
        if r==reps: [hook(h) for h in HOOKS]
        N.clear(); T.clear()
        stress._CASE_CACHE.clear() if hasattr(stress,"_CASE_CACHE") else None
        res=stress.build_case(season="winter", two_zone=two, dhw=dhw, config={k:v for k,v in cfg.items()})
        out("hooked" if hooked else "plain", res["solve_thread_ms"]/1e3, f"evals={res['solver_evals']} calls={res['solver_calls']} simsteps={res['solver_simulate_steps']} cost={getattr(res['result'],'optimized_cost',getattr(res['result'],'total_cost',None))}")
else:
    from datetime import datetime, timedelta, timezone
    from harness import FakeEntry, FakeHass, FakeState
    from heatpump_optimizer import coordinator as cm
    from homeassistant.util import dt as dt_util
    jobs=collections.Counter(); jt=collections.Counter()
    def inline(fn,a,_c=None):
        t=time.process_time()
        try: return fn(*a)
        finally: jobs[fn.__name__]+=1; jt[fn.__name__]+=time.process_time()-t
    cm._run_in_process=inline
    [hook(h) for h in HOOKS]
    t0=datetime(2026,1,15,12,7,tzinfo=timezone.utc); dt_util.freeze(t0)
    full={**cfg,"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor","two_zone_mode":"on" if two else "off"}
    if not dhw: full["dhw_tank_volume"]=0.0
    hass=FakeHass()
    for s,v in {"sensor.indoor":"21.0","sensor.outdoor":"-3.0","sensor.r1":"21.0","sensor.r2":"21.0","sensor.r3":"21.0"}.items(): hass.states.set(s,FakeState(v))
    coord=cm.HeatPumpOptimizerCoordinator(hass,FakeEntry(data=full))
    h0=t0.replace(minute=0)
    coord._prices=[{"total":round(0.6+0.5*(h%12)/12,4),"level":"NORMAL","starts_at":(h0+timedelta(hours=h-2)).isoformat()} for h in range(50)]
    coord._weather_forecast=[{"datetime":(h0+timedelta(hours=h)).isoformat(),"temperature":-5.0,"wind_speed":3.0,"precipitation":0.0,"humidity":85.0} for h in range(48)]
    async def nf(): return None
    coord._fetch_tibber_prices=coord._fetch_weather_forecast=coord._fetch_solar_forecast=nf
    async def go():
        await asyncio.gather(*getattr(hass,"_tasks",[]))
        for i in range(reps+1):
            t=t0+timedelta(minutes=30*i); dt_util.freeze(t)
            for s in ("sensor.indoor","sensor.outdoor"): hass.states.set(s, FakeState("%.2f"%(21-0.05*i) if s=="sensor.indoor" else "-3.0"))
            N.clear(); T.clear(); jobs.clear(); jt.clear(); c=time.process_time()
            await coord._async_update_data()
            out(f"cycle{i}", time.process_time()-c, dict(interval=str(coord.update_interval), jobs={k:[v,round(jt[k]*1e3,1)] for k,v in jobs.items()}))
    asyncio.run(go())
