"""M4 lead: the what-if steady pair (whatif.steady_pair) solves its live and
its what-if half in two executor jobs, each built on the loop by
``_whatif_solve`` *after* the previous await, reading the coordinator's live
state (mold floor from the humidity sensor, confidence margins from
_accuracy, _pump_signals blocks, _mode, the approach) afresh each time.

A loop-side writer landing while the live half is in the executor makes
the two halves plan against different floors. Measured with an IDENTITY
what-if (overrides with no effect): its monthly_steady_cost_delta must be 0.

Real asyncio loop + ThreadPoolExecutor; the in-process route (the process
route builds the job identically on the loop, the solve's thread is irrelevant).

Run: cd <tree> && PYTHONPATH=tests/hastub python3 race_steady_pair.py [--no-writer] [--perturb]
  --no-writer  null control: same run, the writer does not fire
  --perturb    in memory, _mold_floor_series memoised per async_simulate call
               (both halves read one floor series), the fix's shape
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import asyncio, pickle, threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import golden
from homeassistant.util import dt as dt_util
import heatpump_optimizer.coordinator as C
from heatpump_optimizer.optimizer import optimize_in_process as REAL_OIP
from harness import FakeState

NO_WRITER = "--no-writer" in sys.argv
PERTURB = "--perturb" in sys.argv
SEQUENTIAL = "--sequential" in sys.argv   # no overlap: rh reports BETWEEN two identity asks
RH_TO = next((a.split("=")[1] for a in sys.argv if a.startswith("--rh=")), "68")
OVERRIDES = {"power_cap_kw": 1000.0}  # far above max power: no effect on any solve
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "alias_scan.py")).read().replace("\nmain()\n", "\n")
AS = {"__file__": os.path.join(here, "alias_scan.py")}
exec(compile(src, AS["__file__"], "exec"), AS)
AS["MANUAL"] = False

async def run():
    loop = asyncio.get_running_loop()
    pool = ThreadPoolExecutor(max_workers=2)
    hass, coord = AS["build"]("max")
    hass.async_add_executor_job = lambda fn, *a: loop.run_in_executor(pool, fn, *a)
    async def no_worker(*a, **k):
        raise C.ProcessWorkerUnavailable("race-harness: in-process route")
    C._await_process = no_worker
    hass.states.set("sensor.rh", FakeState("50", last_updated=dt_util.utcnow()))
    # a published plan to shadow
    now = dt_util.now()
    rec = coord._solve_record(C.plan_step_start(now), coord._forecast_arrays(now))
    coord._optimization_result = REAL_OIP(rec.optimizer(), rec.inputs)

    held_inputs = []
    paused, resume = threading.Event(), threading.Event()
    def hooked(optimizer, inputs):
        if inputs.held_start:
            held_inputs.append(inputs)
            if len(held_inputs) == 1 and not SEQUENTIAL:   # the live half is in the executor
                paused.set(); resume.wait(120)
        return REAL_OIP(optimizer, inputs)
    C.optimize_in_process = hooked
    if PERTURB:
        real = type(coord)._mold_floor_series
        memo = {}
        coord._mold_floor_series = lambda outdoor, target_cap=None: memo.setdefault(target_cap, real(coord, outdoor, target_cap))

    if SEQUENTIAL:
        resume.set()  # never pause
        first = await coord.async_simulate(dict(OVERRIDES), limited=False, steady=True)
        print(f"RESULT first_ask_identity_monthly_steady_cost_delta={first.get('monthly_steady_cost_delta')}")
        if not NO_WRITER:
            W=os.environ["RVW"]; ctx=C._ctx_of(coord)
            if W=="rh": hass.states.set("sensor.rh", FakeState(RH_TO, last_updated=dt_util.utcnow()))
            if W=="target": ctx.publish(coord, opt_config=C.replace(ctx._opt_config, target_temp=ctx._opt_config.target_temp+1.0)) if os.environ.get("PUB") else setattr(ctx._opt_config,"target_temp",ctx._opt_config.target_temp+1.0)
            if W=="ua": ctx._thermal_params.heat_loss_coefficient*=1.3
            if W=="prices": coord._prices=[{**r,"total":r["total"]*1.5} for r in coord._prices]
            if W=="mode": coord._pump_signals.space_blocked = True
            if W=="room": ctx._current_state.room_temperature-=1.0
            if W=="none": pass
        held_inputs.clear()
        coord.__dict__.pop("_mold_memo", None)
    task = asyncio.ensure_future(coord.async_simulate(dict(OVERRIDES), limited=False, steady=True))
    while not paused.is_set() and not task.done():
        await asyncio.sleep(0.01)
    if paused.is_set() and not NO_WRITER and not SEQUENTIAL:
        # the loop-side writer: the indoor humidity sensor reports (a state
        # machine write, a loop callback), as it does every minute or so
        hass.states.set("sensor.rh", FakeState(RH_TO, last_updated=dt_util.utcnow()))
    resume.set()
    payload = await task
    pool.shutdown(wait=True)
    reached = len(held_inputs)
    floor_gap = float("nan")
    if SEQUENTIAL and reached == 1:
        print("(second ask reused the kept live half: only the what-if half solved)")
    if reached >= 2:
        a, b = held_inputs[0].limits.min_temp_floors, held_inputs[1].limits.min_temp_floors
        floor_gap = 0.0 if a is None and b is None else float(np.max(np.abs(np.asarray(a) - np.asarray(b))))
    print("floors", [None if i.limits.min_temp_floors is None else np.round(i.limits.min_temp_floors[:4],2) for i in held_inputs], "room", coord._current_state.room_temperature)
    print("payload keys:", sorted(k for k in payload if "monthly" in k or "error" in k))
    print(f"RESULT held_solves={reached}")
    print(f"RESULT live_vs_sim_floor_gap_c={floor_gap:.4f}")
    print(f"RESULT identity_monthly_steady_cost_delta={payload.get('monthly_steady_cost_delta')}")
    print(f"RESULT identity_monthly_cost_delta={payload.get('monthly_cost_delta')}")

def main():
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
    dt_util.freeze(golden.START)
    try:
        asyncio.run(run())
    finally:
        dt_util.freeze(None); dt_util.DEFAULT_TIME_ZONE = saved

main()
