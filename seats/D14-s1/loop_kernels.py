"""D14-s1: P10. Model-kernel calls made on the event loop by a what-if, off-loop work excluded.
Metric: loop_kernels = ThermalModel.simulate_* calls entered while no executor or worker job runs, per async_simulate ask.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/loop_kernels.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: see REPORT.md (exact counts); --perturb: up.
Hooked: coordinator:HeatPumpOptimizerCoordinator.async_simulate, thermal_model:ThermalModel.simulate_*.
Perturbation (in memory): coordinator._await_off_loop runs its job on the loop.
Machine: box B7. Counts only; wall per arm is provisional.
"""
import hdr, sys, asyncio, time, inspect
import golden
from harness import FakeHass
from heatpump_optimizer import coordinator as cm, thermal_model as tm
off = [0]; n = {"loop":0,"off":0}; where = {}
for k, f in list(vars(tm.ThermalModel).items()):
    if k.startswith("simulate_") and callable(f):
        def w(self, *a, _f=f, _k=k, **kw):
            n["off" if off[0] else "loop"] += 1
            if not off[0]:
                fr = sys._getframe(1); key = f"{_k}<-{fr.f_code.co_name}"; where[key] = where.get(key,0)+1
            return _f(self, *a, **kw)
        setattr(tm.ThermalModel, k, w)
orig = FakeHass.async_add_executor_job
async def job(self, func, *a):
    off[0] += 1
    try: return await orig(self, func, *a)
    finally: off[0] -= 1
FakeHass.async_add_executor_job = job
keep = []; init = cm.HeatPumpOptimizerCoordinator.__init__
def grab(self, *a, **k): init(self, *a, **k); keep.append(self)
cm.HeatPumpOptimizerCoordinator.__init__ = grab
if "--perturb" in sys.argv:
    async def on_loop(hass, fn, *a): return fn(*a)
    cm._await_off_loop = on_loop
tot = 0
for name, cfg in golden.coordinator_scenarios().items():
    keep.clear(); golden._capture_coordinator(cfg); c = keep[-1]
    for ask in ({"max_temperature": 24.0}, {"target_temperature": 20.0}, {"power_cap_kw": 2.0}, {}):
        for steady in (False, True):
            n.update(loop=0, off=0); where.clear(); t = time.perf_counter()
            r = asyncio.run(c.async_simulate(dict(ask), limited=False, steady=steady)); dt = time.perf_counter()-t
            tot += n["loop"]
            print(f"SEAM {name} ask={ask} steady={steady} loop={n['loop']} off={n['off']} err={r.get('error')} wall={dt:.2f} {where}", flush=True)
print(f"RESULT loop_kernels={tot} calls"); hdr.tail()
