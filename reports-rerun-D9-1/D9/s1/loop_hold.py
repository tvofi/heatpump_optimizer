"""D9.M1 gil_hold: the event loop's longest hold, over a solve and over a whole coordinator cycle.

Metric: maximum gap between 1 ms heartbeat ticks of a task on a real asyncio
loop, with jobs in a real ThreadPoolExecutor and the solve in the real worker
process (``coordinator._await_optimize``, never FakeHass's inline executor);
starvation share = sum of gaps over 5 ms / wall. For a cycle also the longest
single callback of the loop (``asyncio.events.Handle._run``), thread CPU: the
interval asyncio reports as slow, B2's 100 ms after F = 5.
Hooks: coordinator:_await_optimize, optimizer:optimize_in_process,
coordinator:HeatPumpOptimizerCoordinator._async_update_data.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/loop_hold.py --solves
     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/loop_hold.py --cycle --fixture synthetic|owner [--heat] [--features] [--cycles N]
Perturbation: --solves runs both routes: the executor thread (the shipped fallback) against the worker process, and idle
as the null; --cycle: --features raises the longest callback, --no-solar drops the Open-Meteo overlay from it.
Expected: provisional (wall), +-30 %; quiet box, load1 printed.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core cloud x86-64 container.
"""
import _rig
import asyncio
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ARGS = sys.argv[1:]


async def heartbeat(stop, stamps):
    while not stop.is_set():
        stamps.append(time.perf_counter())
        await asyncio.sleep(0.001)


def gaps_of(stamps):
    return [b - a for a, b in zip(stamps, stamps[1:])]


class LoopHass:
    def __init__(self):
        self.loop, self.pool, self.data = asyncio.get_running_loop(), ThreadPoolExecutor(2), {}

    async def async_add_executor_job(self, func, *args):
        return await self.loop.run_in_executor(self.pool, func, *args)


async def solve_arm(name, job, route):
    from heatpump_optimizer import coordinator as cm, optimizer as om
    hass, stop, stamps = LoopHass(), asyncio.Event(), []
    beat = asyncio.create_task(heartbeat(stop, stamps))
    await asyncio.sleep(0.05)
    stamps.clear()
    t0 = time.perf_counter()
    if job is None:
        await asyncio.sleep(2.0)
    elif route == "thread":
        await hass.async_add_executor_job(om.optimize_in_process, *job)
    else:
        await cm._await_optimize(hass, *job)
    wall = time.perf_counter() - t0
    stop.set()
    await beat
    hass.pool.shutdown()
    gaps = gaps_of(stamps)
    _rig.result(f"{route}.{name}.longest_ms", max(gaps) * 1e3, "ms")
    _rig.result(f"{route}.{name}.starvation_share", sum(g for g in gaps if g > 0.005) / wall, "1")
    _rig.result(f"{route}.{name}.wall_s", wall, "s")
    return max(gaps) * 1e3


def solves():
    import golden
    from profiles import solve_inputs

    def job(name):
        b = golden.make(**golden.SCENARIOS[name])
        return b["optimizer"], solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
                                            precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START)

    async def run():
        worst = {"production": [], "thread": []}
        await solve_arm("idle", None, "null")
        warm = job("winter_single_dhw")
        for route in worst:
            await solve_arm("warm", warm, route)
            for name in ("winter_single_dhw", "winter_two_zone_dhw", "winter_two_zone_no_dhw", "valve_storage_smart_write", "wood_coil", "capacity_tariff", "horizon_48h"):
                worst[route].append(await solve_arm(name, job(name), route))
        for route, held in worst.items():
            _rig.result(f"{route}.longest_ms_max", max(held), "ms")
            _rig.result(f"{route}.longest_ms_median", statistics.median(held), "ms")
    asyncio.run(run())


def cycle():
    import cycle_cost
    import stress
    import tracemalloc
    stress.reference_solve()
    tracemalloc.start, tracemalloc.stop, tracemalloc.get_traced_memory = (lambda *a: None), (lambda: None), (lambda: (0, 0))
    import harness
    import replay
    from heatpump_optimizer import coordinator as cm
    sys.setprofile = lambda f: None
    ensure = cm._ensure_worker  # run_fixture puts an inline worker here; the cycles below use the real one
    replay.InProcessWorker = lambda: None
    pool = ThreadPoolExecutor(2)

    async def real_executor(self, func, *args):
        cm._ensure_worker = ensure

        def job():
            began, cpu = time.perf_counter(), time.thread_time()
            try:
                return func(*args)
            finally:
                what = args[0] if getattr(func, "__name__", "") == "_run_in_process" and args else func
                jobs.append((began, time.perf_counter(), (time.thread_time() - cpu) * 1e3, getattr(what, "__name__", str(what))))
        return await asyncio.get_running_loop().run_in_executor(pool, job)
    harness.FakeHass.async_add_executor_job = real_executor

    handles, parts, rows, entities, jobs = [], [], [], [], []
    run_handle = asyncio.events.Handle._run

    def timed_run(self):
        t, w = time.thread_time(), time.perf_counter()
        parts.clear()
        try:
            return run_handle(self)
        finally:
            handles.append((time.thread_time() - t, sorted(parts, reverse=True)[:6], w, time.perf_counter()))
    asyncio.events.Handle._run = timed_run

    C = cm.HeatPumpOptimizerCoordinator

    def part(owner, attr):
        fn = vars(owner)[attr]

        def timed(*a, **k):
            t = time.thread_time()
            try:
                return fn(*a, **k)
            finally:
                parts.append((round((time.thread_time() - t) * 1e3, 1), attr))
        setattr(owner, attr, timed)
    for attr in ("_forecast_arrays", "_build_data_dict", "_apply_open_meteo", "_insight_view", "_solar_forecast_view", "_solve_hubs", "_capture_diagnosis_inputs", "_file_lead_predictions"):
        if attr in vars(C):
            part(C, attr)
    part(cm, "overlay_humidity_snow") if hasattr(cm, "overlay_humidity_snow") else None

    solar_on, _ = _rig.with_open_meteo(C)
    update = C._async_update_data

    async def beaten(self):
        if "--features" in ARGS and "--no-solar" not in ARGS:
            solar_on(self)
        stop, stamps = asyncio.Event(), []
        beat = asyncio.create_task(heartbeat(stop, stamps))
        await asyncio.sleep(0.02)
        handles.clear(); stamps.clear(); jobs.clear()
        t0 = time.perf_counter()
        data = await update(self)
        self.data, was = data, self.data
        t = time.thread_time()
        for e in entities:  # async_update_listeners: every entity's state write follows in the same callback
            try:
                getattr(e, "native_value", None), getattr(e, "is_on", None), getattr(e, "extra_state_attributes", None)
            except Exception:
                pass
        parts.append((round((time.thread_time() - t) * 1e3, 1), "entities"))
        self.data = was
        await asyncio.sleep(0)
        await asyncio.sleep(0.005)
        wall = time.perf_counter() - t0
        stop.set()
        await beat
        width, a, b = max(((y - x, x, y) for x, y in zip(stamps, stamps[1:])), default=(0.0, 0.0, 0.0))
        beside = [(name, f"{(q - p) * 1e3:.0f}ms wall {ms:.0f}ms cpu") for p, q, ms, name in jobs if p < b and q > a]
        within = [(f"{(q - p) * 1e3:.0f}ms wall {c * 1e3:.0f}ms cpu", said[:2]) for c, said, p, q in handles if p < b and q > a and q - p > 0.002]
        print(f"GAP {width * 1e3:.1f}ms jobs={beside} callbacks={within}", flush=True)
        rows.append({"gap": max(gaps_of(stamps), default=0.0) * 1e3, "share": sum(g for g in gaps_of(stamps) if g > 0.005) / wall,
                     "handle": max(handles, key=lambda h: h[0]), "loop": sum(h[0] for h in handles) * 1e3, "wall": wall, "forecasts": 0})
        return data
    C._async_update_data = beaten
    sweep = replay.sweep

    def keep(found, *a):
        entities[:] = found
        return sweep(found, *a)
    replay.sweep = keep
    out = replay.run_fixture(cycle_cost.fixture(), None)
    for i, r in enumerate(rows):
        print(f"CYCLE {i:2d} longest_gap={r['gap']:.1f}ms longest_callback={r['handle'][0] * 1e3:.1f}ms {r['handle'][1]} loop_total={r['loop']:.1f}ms share={r['share']:.3f} wall={r['wall']:.2f}s")
    print("CYCLE_ERRORS", out["counts"]["cycle"], out["results"]["cycle"][:2])
    warm = rows[1:] or rows
    for key, values in (("longest_gap", [r["gap"] for r in warm]), ("longest_callback_cpu", [r["handle"][0] * 1e3 for r in warm]), ("loop_total_cpu", [r["loop"] for r in warm])):
        _rig.result(f"cycle.{key}_ms_median", statistics.median(values), "ms")
        _rig.result(f"cycle.{key}_ms_max", max(values), "ms")
    _rig.result("cycle.longest_callback_pi_ms_at_F5_median", 5 * statistics.median(r["handle"][0] * 1e3 for r in warm), "ms")
    _rig.result("cycles", len(rows), "count")


if __name__ == "__main__":
    solves() if "--solves" in ARGS else cycle()
    _rig.footer()
