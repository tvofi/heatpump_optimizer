"""D14-s1: P10. Model-kernel calls made on the event loop by a user's what-if, over a coordinator holding a real plan.
Metric: loop_kernels = outermost ThermalModel.simulate_* calls entered in this process while no executor job runs, summed over asks.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/loop_kernels.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: loop_kernels=0 with answered=asks (exact); --perturb: up.
Hooked: coordinator:HeatPumpOptimizerCoordinator.async_simulate, thermal_model:ThermalModel.simulate_*. Builder: tests/features.py:_solve_coord.
Perturbation (in memory): coordinator._await_off_loop runs its job on the loop. Complements tests/replay.py's six P10 arms.
Machine: box B7. Counts only; wall per ask is provisional.
"""
import hdr, sys, asyncio, time
from datetime import timedelta
from harness import FakeHass, FakeEntry, FakeState, EndedTask
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as cm, thermal_model as tm, whatif
from borrow import borrow
ns = dict(_FakeHass=FakeHass, _FakeEntry=FakeEntry, FakeState=FakeState, EndedTask=EndedTask, Coord=cm.HeatPumpOptimizerCoordinator, _asyncio=asyncio, dt_util=dt_util, timedelta=timedelta)
borrow(ns, "_SolveHass", "_solve_coord")
off = [0]; dep = [0]; n = {"loop": 0, "off": 0}; where = {}
for k, f in list(vars(tm.ThermalModel).items()):
    if k.startswith("simulate_") and callable(f):
        def w(self, *a, _f=f, _k=k, **kw):
            if not dep[0]:
                n["off" if off[0] else "loop"] += 1
                if not off[0]: key = f"{_k}<-{sys._getframe(1).f_code.co_name}"; where[key] = where.get(key, 0) + 1
            dep[0] += 1
            try: return _f(self, *a, **kw)
            finally: dep[0] -= 1
        setattr(tm.ThermalModel, k, w)
H = ns["_SolveHass"]; orig = H.async_add_executor_job
async def job(self, func, *a):
    off[0] += 1
    try: return await orig(self, func, *a)
    finally: off[0] -= 1
H.async_add_executor_job = job
if "--perturb" in sys.argv:
    async def on_loop(hass, fn, *a): return fn(*a)
    cm._await_off_loop = on_loop
async def main():
    c = ns["_solve_coord"](); await c.async_run_optimization(); tot = ok = asks = 0
    print("plan", c._optimization_result is not None, "cycle", n, where)
    for ask in ({"target_temp": 20.5}, {"max_temp": 21.5}, {"power_cap_kw": 3.0}, {"min_temp": 18.0}):
        for steady in (False, True):
            whatif.state_for(c).last_at = None; n.update(loop=0, off=0); where.clear(); t = time.perf_counter()
            r = await c.async_simulate(dict(ask), steady=steady); asks += 1; ok += "simulated_cost" in r; tot += n["loop"]
            print(f"SEAM ask={ask} steady={steady} loop={n['loop']} executor={n['off']} err={r.get('error')} wall={time.perf_counter()-t:.2f} {where}", flush=True)
    print(f"RESULT asks={asks} asks"); print(f"RESULT answered={ok} asks"); print(f"RESULT loop_kernels={tot} calls")
asyncio.run(main()); hdr.tail(); cm._shutdown_process_pool()
