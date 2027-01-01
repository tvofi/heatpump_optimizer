"""V2+V3 for D14-s2-71. Real coordinator cycle; async_shutdown injected after k event-loop turns, for every k.
Run from the worktree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D14-3/v2_71_shutdown_sweep.py
Metric: injection points k at which the torn-down coordinator survives two gc passes. Only boundaries are stubbed:
the input fetch (yields 3 turns), the solver (one real solve, replayed, yields 3 turns), executor and Store (yield 1)."""
import asyncio, gc, logging, sys, tracemalloc, weakref
from datetime import timedelta
from pathlib import Path
sys.path[:0] = [str(Path.cwd() / "custom_components"), str(Path.cwd() / "tests")]
logging.disable(logging.CRITICAL)
import golden
from harness import FakeEntry, FakeHass, _process_on_unload
from homeassistant.helpers import storage
from homeassistant.helpers.update_coordinator import UpdateFailed
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as C, solve_gate, work
dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
dt_util.freeze(golden.START)

class Hass(FakeHass):
    async def async_add_executor_job(self, f, *a):
        await asyncio.sleep(0)
        return f(*a)
_save = storage.Store.async_save
async def save(self, data):
    await asyncio.sleep(0)
    return await _save(self, data)
storage.Store.async_save = save
CACHE = {}
async def solver(hass, optimizer, inputs, *a, **k):
    for _ in range(3): await asyncio.sleep(0)
    if "r" not in CACHE: CACHE["r"] = optimizer.optimize(inputs=inputs)
    return CACHE["r"]
C._await_optimize = solver
CFG = golden.coordinator_scenarios()["coord_dhw"]
S = golden.START
PR = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "starts_at": (S + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
WX = [{"datetime": (S + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
ERR = {}
async def one(case, k, fixed=False):
    hass = Hass(); entry = FakeEntry(data=CFG, entry_id=f"v_{case}_{k}"); coord = C.HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices, coord._weather_forecast = list(PR), list(WX); coord._solar_radiation_forecast = [0.0] * 48
    coord._skip_solve_once = False
    n = [0]
    async def read(self=None):
        n[0] += 1
        for _ in range(3): await asyncio.sleep(0)
        if case == "now_fetch_fails": raise UpdateFailed("price outage")
    coord._async_read_inputs = read
    gate = solve_gate.gate_for(coord)
    if case == "auto_killed_pace": gate.pace = gate.pace._replace(kills=1)
    if case.startswith("now"): coord._mode = C.MODE_COMFORT; job = solve_gate.async_optimize_now(coord)
    else: coord._mode = C.MODE_AUTO; job = coord._async_update_data()
    t = asyncio.ensure_future(job)
    for _ in range(k):
        if t.done(): break
        await asyncio.sleep(0)
    done = t.done(); wrote = bool(gate.extras)
    await coord.async_shutdown()
    await _process_on_unload(entry)  # as Home Assistant does once async_unload_entry returns
    r = (await asyncio.gather(t, return_exceptions=True))[0]
    if isinstance(r, Exception) and not isinstance(r, UpdateFailed): ERR[repr(r)[:160]] = ERR.get(repr(r)[:160], 0) + 1
    if fixed: gate.extras = ()
    solved = gate.landed or wrote
    ref = weakref.ref(coord); del coord._async_read_inputs, coord, hass, entry, gate, t, job, read, r
    return ref, done, wrote
def run(case, k, fixed=False):
    ref, done, wrote = asyncio.run(one(case, k, fixed)); gc.collect(); gc.collect()
    a = ref() is not None; solve_gate._GATES.clear(); gc.collect()
    return a, done, wrote, ref() is not None
for case in ("auto", "auto_killed_pace", "now_fixed_mode", "now_fetch_fails"):
    alive, other, total, k = [], 0, 0, 0
    while True:
        a, done, wrote, still = run(case, k); total += 1
        if a: alive.append(k)
        other += still
        if done or k > 150: break
        k += 1
    fx = sum(run(case, j, True)[0] for j in alive)
    print(f"RESULT {case}: retained_at={len(alive)} of {total} injection points, turns={alive}, finished_cycle_retained={alive[-1:] == [k]}, after_fix={fx}, retained_by_other_roots={other}")
print("errors", ERR)
tracemalloc.start(); gc.collect(); b0 = tracemalloc.get_traced_memory()[0]; keep = []
ks = 999
for i in range(4): asyncio.run(one("now_fetch_fails", ks + i))
gc.collect(); b1 = tracemalloc.get_traced_memory()[0]; held = len(solve_gate._GATES); solve_gate._GATES.clear(); gc.collect(); gc.collect(); b2 = tracemalloc.get_traced_memory()[0]
print(f"RESULT bytes_freed_by_dropping_gates={(b1-b2)/max(held,1)/1e6:.3f} MB per retained coordinator (held={held})")
