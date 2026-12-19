"""M4 race harness: loop-side writers run while the solve's executor job is
in flight, on a real asyncio loop and a real ThreadPoolExecutor.

The production seam is reproduced line for line: ``_solve_record`` on the
loop, ``_warm_seeded(record.optimizer())``, then ``_await_optimize``.
The executor thread is paused at two hook points with threading.Events:
  P1  inside ``_run_in_process`` at ``pickle.dumps`` (the process route
      serialises the job on the executor thread), and
  P2  at the start of the in-process solve (``optimize_in_process``, the
      #511 fallback route, which shares the interpreter with the loop).
At each pause the loop runs every writer (named below), then the job's
bytes are compared with the bytes taken before the writers ran, and the
plan is compared with a control solve of the pre-writer bytes.

Run: cd <tree> && PYTHONPATH=tests/hastub python3 race_solve.py [--alias-perturb]
  --alias-perturb  in memory, makes ``_baseline_house_load`` return a
                   coordinator-held array (an alias) to show the harness moves.
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asyncio, pickle, threading, traceback, dataclasses
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import numpy as np
import golden
from homeassistant.util import dt as dt_util
import heatpump_optimizer.coordinator as C
from heatpump_optimizer.optimizer import optimize_in_process as REAL_OIP
from heatpump_optimizer.accuracy import AccuracySample
from harness import FakeState

PERTURB = "--alias-perturb" in sys.argv
BRUTE = "--brute" in sys.argv
REAL_AWAIT_PROCESS = C._await_process
import importlib.util
spec = importlib.util.spec_from_file_location("alias_scan_mod", os.path.join(os.path.dirname(os.path.abspath(__file__)), "alias_scan.py"))
# reuse build()/max_cfg() from alias_scan without running its main()
src = open(spec.origin).read().replace("\nmain()\n", "\n")
AS = {}
exec(compile(src, spec.origin, "exec"), AS)

writer_errors = []

def install_perturb(coord):
    """The one-line production edit, in memory: ``_baseline_house_load``
    refills a buffer the coordinator keeps instead of returning a fresh
    array (``buf[:n] = baseline; return buf[:n]``)."""
    real = type(coord)._baseline_house_load
    def cached(n_steps, _c=coord):
        buf = _c.__dict__.setdefault("_race_baseline_buf", np.zeros(4096))
        buf[:n_steps] = real(_c, n_steps)
        return buf[:n_steps]
    coord._baseline_house_load = cached

def brute_inplace(coord):
    """Mutate, in place, every mutable container one or two hops from the
    coordinator (and the per-coordinator module registries): what any
    in-place writer could do, whether or not this audit found it."""
    n = 0
    seen = set()
    def touch(obj, depth):
        nonlocal n
        if id(obj) in seen or depth > 2:
            return
        seen.add(id(obj))
        try:
            if isinstance(obj, np.ndarray):
                if obj.flags.writeable and obj.size and obj.dtype.kind == "f":
                    obj[...] = obj * 1.5 + 7.0; n += 1
                return
            if isinstance(obj, list):
                for v in list(obj): touch(v, depth + 1)
                if all(isinstance(v, float) for v in obj) and obj:
                    obj[:] = [v * 1.5 + 7.0 for v in obj]; n += 1
                return
            if isinstance(obj, dict):
                for v in list(obj.values()): touch(v, depth + 1)
                obj["__race_probe__"] = 1; n += 1
                return
            if hasattr(obj, "__dict__") and type(obj).__module__.startswith("heatpump_optimizer") \
                    and not (dataclasses.is_dataclass(obj) and type(obj).__dataclass_params__.frozen):
                for k, v in list(vars(obj).items()):
                    touch(v, depth + 1)
        except Exception as e:  # a frozen/readonly target: not writable by any writer either
            pass
    for k, v in list(vars(coord).items()):
        if k in ("hass", "entry", "_ctx", "data", "_listeners"):
            continue
        touch(v, 0)
    return n

async def loop_writers(coord, hass):
    """Every loop-side writer of the d1-solve-state attributes that can run
    while the solve's executor job is in flight (they are loop callbacks:
    services, state-change listeners, the update cycle's input read)."""
    done = []
    async def step(name, coro_or_fn):
        try:
            r = coro_or_fn()
            if asyncio.iscoroutine(r):
                await r
            done.append(name)
        except Exception as e:
            writer_errors.append(f"{name}: {type(e).__name__}: {e}")
    now = dt_util.now()
    # hass: every state the solve read changes
    def states():
        for eid in list(getattr(hass.states, "_states", {}) or {}):
            pass
        hass.states.set("sensor.rh", FakeState("95", last_updated=dt_util.utcnow()))
        hass.states.set("sensor.house", FakeState("9000", last_updated=dt_util.utcnow()))
    await step("hass.states", states)
    await step("_async_read_inputs (rebinds _pump_signals, _external_heat_active, measured powers; feeds _external_heat/_peak_guard/_peak_tracker/_vent_cusum in place)", coord._async_read_inputs)
    await step("async_set_mode (_mode)", lambda: coord.async_set_mode("comfort", refresh=False))
    await step("async_set_away (_away_state)", lambda: coord.async_set_away(True, refresh=False) if "refresh" in coord.async_set_away.__code__.co_varnames else coord.async_set_away(True))
    await step("_away_state rebind", lambda: setattr(coord, "_away_state", dataclasses.replace(coord._away_state, override_active=not coord._away_state.override_active)))
    await step("manual clear (_manual_override)", lambda: setattr(coord, "_manual_override", None))
    await step("adopt_action (_current_action)", lambda: coord.adopt_action(coord._current_action))
    def acc():
        for i in range(60):
            coord._accuracy.record(AccuracySample(when=now - timedelta(minutes=15 * i), predicted_temp=21.0, actual_temp=19.0 + (i % 5),
                                                  predicted_power_kw=1.0, actual_power_kw=2.5))
        coord._accuracy.restart_evidence(now)
    await step("_accuracy.record/restart_evidence (in place)", acc)
    await step("_measured_house_power/_measured_power rebind", lambda: (setattr(coord, "_measured_house_power", 8.0), setattr(coord, "_measured_power", 0.5)))
    await step("_baseline_house_load(1) (the fuse advisor's loop-side read, coordinator.py:8746)", lambda: coord._baseline_house_load(1))
    await step("_capacity_envelope in place", lambda: coord._capacity_envelope.update({k: [0.5, 900.0] for k in range(-8, 6)}))
    await step("_external_heat_active rebind", lambda: setattr(coord, "_external_heat_active", not coord._external_heat_active))
    return done

def job_bytes(optimizer, inputs):
    return pickle.dumps((REAL_OIP, (optimizer, inputs)), protocol=pickle.HIGHEST_PROTOCOL)

def diff_fields(a_bytes, b_bytes):
    a = pickle.loads(a_bytes)[1]; b = pickle.loads(b_bytes)[1]
    out = []
    def cmp(x, y, path):
        if dataclasses.is_dataclass(x) and not isinstance(x, type):
            for f in dataclasses.fields(x):
                cmp(getattr(x, f.name), getattr(y, f.name), f"{path}.{f.name}")
        elif isinstance(x, np.ndarray):
            if not (isinstance(y, np.ndarray) and x.shape == y.shape and np.array_equal(x, y, equal_nan=True)):
                out.append(path)
        elif hasattr(x, "__dict__") and not isinstance(x, type):
            for k in vars(x):
                cmp(vars(x)[k], vars(y).get(k), f"{path}.{k}")
        else:
            try:
                if pickle.dumps(x) != pickle.dumps(y): out.append(path)
            except Exception:
                pass
    cmp(a[0], b[0], "optimizer"); cmp(a[1], b[1], "inputs")
    return out

async def run():
    loop = asyncio.get_running_loop()
    pool = ThreadPoolExecutor(max_workers=2)
    hass, coord = AS["build"]("max")
    hass.async_add_executor_job = lambda fn, *a: loop.run_in_executor(pool, fn, *a)
    if PERTURB:
        install_perturb(coord)
    results = {}
    for point in ("P1_pickle", "P2_inprocess"):
        paused, resume = threading.Event(), threading.Event()
        box = {}
        real_dumps = pickle.dumps
        def hooked_dumps(obj, *a, **k):
            if point == "P1_pickle" and isinstance(obj, tuple) and obj and obj[0] is REAL_OIP:
                box["pre"] = box["pre_loop"]
                paused.set(); resume.wait(120)
                b = real_dumps(obj, *a, **k)
                box["at_pickle"] = b
                raise RuntimeError("race-harness: stop before spawning a worker")
            return real_dumps(obj, *a, **k)
        def hooked_oip(optimizer, inputs):
            if point == "P2_inprocess":
                paused.set(); resume.wait(120)
                box["at_solve"] = real_dumps((REAL_OIP, (optimizer, inputs)), protocol=pickle.HIGHEST_PROTOCOL)
            return REAL_OIP(optimizer, inputs)
        C.pickle = type("P", (), {"dumps": staticmethod(hooked_dumps), "load": staticmethod(pickle.load),
                                    "loads": staticmethod(pickle.loads), "HIGHEST_PROTOCOL": pickle.HIGHEST_PROTOCOL})
        if point == "P2_inprocess":
            C.optimize_in_process = hooked_oip
            async def no_worker(*a, **k):
                raise C.ProcessWorkerUnavailable("race-harness: force the in-process route")
            C._await_process = no_worker
        try:
            now = dt_util.now(); solve_now = C.plan_step_start(now)
            horizon = coord._forecast_arrays(now)
            await coord._resolve_away()
            record = coord._solve_record(solve_now, horizon)          # production line 6311
            opt = C._warm_seeded(coord, record.optimizer())             # line 6334
            box["pre_loop"] = job_bytes(opt, record.inputs)
            C._CURRENT_ENTRY_ID.set(coord.entry.entry_id)
            task = asyncio.ensure_future(C._await_optimize(hass, opt, record.inputs))  # line 6337
            while not paused.is_set():
                await asyncio.sleep(0.005)
                if task.done(): break
            done = await loop_writers(coord, hass)
            after_prod = job_bytes(opt, record.inputs)
            prod_changed = diff_fields(box["pre_loop"], after_prod)
            # payload right after the production writers, while the job is in flight
            try:
                coord._build_data_dict(); payload_mid_ok = True
            except Exception as e:
                payload_mid_ok = False; print("   mid-solve payload raised:", type(e).__name__, e); traceback.print_exc()
            if BRUTE:
                nb = brute_inplace(coord); done.append(f"brute_inplace({nb} containers)")
            resume.set()
            exc = None
            try:
                result = await task
            except Exception as e:
                exc = e; result = None
            after = box.get("at_pickle") or box.get("at_solve")
            changed = diff_fields(box["pre_loop"], after) if after else ["<hook not reached>"]
            control = REAL_OIP(*pickle.loads(box["pre_loop"])[1])
            same_plan = result is not None and np.array_equal(np.asarray(result.power_schedule), np.asarray(control.power_schedule))
            results[point] = (prod_changed, exc, same_plan, done, payload_mid_ok, changed)
            print(f"POINT {point}: writers_run={len(done)} prod_writer_fields_changed={prod_changed} fields_changed_at_hook={changed} exc={exc!r} plan_equals_control={same_plan} payload_mid_ok={payload_mid_ok}")
            for d in done: print(f"   writer: {d}")
            # the payload built on the loop right after: must not raise
        finally:
            C.pickle = pickle
            C.optimize_in_process = REAL_OIP
            C._await_process = REAL_AWAIT_PROCESS
        # fresh coordinator state for the second point
        hass, coord = AS["build"]("max")
        hass.async_add_executor_job = lambda fn, *a: loop.run_in_executor(pool, fn, *a)
        if PERTURB:
            install_perturb(coord)
    pool.shutdown(wait=True)
    torn = sum(len(v[0]) for v in results.values())
    print(f"RESULT torn_fields={torn}")
    print(f"RESULT solve_exceptions={sum(1 for v in results.values() if v[1] is not None and 'race-harness' not in str(v[1]))}")
    print(f"RESULT plan_mismatch={sum(1 for v in results.values() if not v[2])}")
    print(f"RESULT payload_errors={sum(1 for v in results.values() if not v[4])}")
    print(f"RESULT fields_changed_at_hook={sum(len(v[5]) for v in results.values())}")
    print(f"RESULT writer_errors={len(writer_errors)}")
    for w in writer_errors: print("   writer error:", w)

def main():
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
    dt_util.freeze(golden.START)
    try:
        asyncio.run(run())
    finally:
        dt_util.freeze(None); dt_util.DEFAULT_TIME_ZONE = saved

main()
