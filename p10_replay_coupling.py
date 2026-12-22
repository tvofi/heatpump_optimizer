#!/usr/bin/env python3
"""P10 replay detector for coupled two-tank flow-lift coupling estimation.

Metric: count of ThermalModel.simulate_* kernel calls executed directly on the
event loop (outside process_worker.run_worker and outside executor jobs) while
replaying 3 intervals of a joined two-tank install through the real
HeatPumpOptimizerCoordinator._record_accuracy -> _fold_flow_lift ->
FlowCurveBias.fold_coupling -> flow_lift.coupling_sample path.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/p10_replay_coupling.py
Perturbation: --arm separate sets tank_coupling="separate" and
pump_inlet="buffer_bottom" (expected loop_calls=0); --arm patch-off replaces
flow_lift.coupling_sample with None return (expected loop_calls=0); default
--arm joined uses tank_coupling="joined", pump_inlet="joining_pipe" (expected
loop_calls=2 across 3 intervals, all in flow_lift.py:coupling_sample).
Tolerance: exact (count).
Baseline SHA: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import resource
import sys
import threading
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return resource.getrusage(resource.RUSAGE_SELF).ru_nswap


def run_arm(arm: str) -> tuple[int, int, int, int, int, dict[str, int], list[float]]:
    import harness
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import coordinator as cm
    from heatpump_optimizer import flow_lift
    from heatpump_optimizer import process_worker as pw
    from heatpump_optimizer import thermal_model as tm

    tl = threading.local()
    routes: Counter[str] = Counter()
    loop_sites: Counter[str] = Counter()

    def site() -> str:
        f = sys._getframe(2)
        while f is not None:
            fn = f.f_code.co_filename.replace("\\", "/")
            if "/heatpump_optimizer/" in fn and not fn.endswith("thermal_model.py"):
                return f"{Path(fn).name}:{f.f_code.co_name}"
            f = f.f_back
        return "?"

    orig_kernels = {}
    for name in dir(tm.ThermalModel):
        if not name.startswith("simulate_"):
            continue
        real = getattr(tm.ThermalModel, name)
        orig_kernels[name] = real

        def _make_wrap(fn):
            def wrap(*a, **k):
                if not getattr(tl, "inside", 0):
                    route = (
                        "worker"
                        if getattr(tl, "worker", 0)
                        else "executor"
                        if getattr(tl, "executor", 0)
                        else "loop"
                    )
                    routes[route] += 1
                    if route == "loop":
                        loop_sites[f"{site()}->{fn.__name__}"] += 1
                tl.inside = getattr(tl, "inside", 0) + 1
                try:
                    return fn(*a, **k)
                finally:
                    tl.inside -= 1

            return wrap

        setattr(tm.ThermalModel, name, _make_wrap(real))

    orig_run_worker = pw.run_worker

    def wrap_worker(*a, **k):
        tl.worker = getattr(tl, "worker", 0) + 1
        try:
            return orig_run_worker(*a, **k)
        finally:
            tl.worker -= 1

    pw.run_worker = wrap_worker
    orig_exec = harness.FakeHass.async_add_executor_job

    async def wrap_exec(self, func, *args):
        tl.executor = getattr(tl, "executor", 0) + 1
        try:
            return await orig_exec(self, func, *args)
        finally:
            tl.executor -= 1

    harness.FakeHass.async_add_executor_job = wrap_exec

    orig_fold_coupling = flow_lift.FlowCurveBias.fold_coupling
    fold_calls = [0]

    def spy_fold_coupling(self, *a, **k):
        fold_calls[0] += 1
        return orig_fold_coupling(self, *a, **k)

    flow_lift.FlowCurveBias.fold_coupling = spy_fold_coupling
    orig_cs = flow_lift.coupling_sample
    cs_calls = [0]

    def spy_cs(*a, **k):
        cs_calls[0] += 1
        if arm == "patch-off":
            return None
        return orig_cs(*a, **k)

    flow_lift.coupling_sample = spy_cs

    coupling = "separate" if arm == "separate" else "joined"
    inlet = "buffer_bottom" if arm == "separate" else "joining_pipe"
    hass = harness.FakeHass()
    entry = harness.FakeEntry(
        data={},
        options={
            "topology_layout": "two_tank_4way",
            "two_zone_mode": "on",
            "mixing_valve_mode": "smart_write",
            "wood_furnace_enabled": True,
            "external_heat_enabled": True,
            "tank_coupling": coupling,
            "pump_inlet": inlet,
            "wood_tank_volume": 500,
            "buffer_tank_volume": 200,
            "buffer_tank_temp_entity": "sensor.buf",
            "wood_tank_top_entity": "sensor.wt",
            "wood_tank_bottom_entity": "sensor.wb",
            "heat_pump_supply_temp_entity": "sensor.sup",
            "heat_pump_power_entity": "sensor.pwr",
            "optimization_interval": 15,
        },
    )
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    coord._measured_power = 2.5
    coord._current_state.outdoor_temperature = 0.0
    coord._current_state.buffer_tank_temperature = 50.0
    coord._current_action = {"power": 2.5, "dhw_power": 0.0}
    coord._thermal_params.charge_offset_space_k = 5.0
    t0 = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)

    try:
        for k, wood_c in ((1, 30.0), (2, 31.0), (3, 32.0)):
            now = t0 + timedelta(minutes=15 * k)
            dt_util.freeze(now)
            coord._current_state.wood_tank_temperature = wood_c
            coord._flow_bias.observe_temps(55.0, heat_output_kw=8.0, returned=40.0)
            coord._pending_prediction = {
                "when": now - timedelta(minutes=15),
                "split": (2.5, 0.0),
                "power": 2.5,
            }
            coord._record_accuracy()
    finally:
        dt_util.freeze(None)
        for name, real in orig_kernels.items():
            setattr(tm.ThermalModel, name, real)
        pw.run_worker = orig_run_worker
        harness.FakeHass.async_add_executor_job = orig_exec
        flow_lift.FlowCurveBias.fold_coupling = orig_fold_coupling
        flow_lift.coupling_sample = orig_cs

    return (
        routes["loop"],
        routes["executor"],
        routes["worker"],
        fold_calls[0],
        cs_calls[0],
        dict(loop_sites),
        list(coord._flow_bias.coupling.samples),
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=("all", "joined", "separate", "patch-off"), default="all")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    arms = ("joined", "separate", "patch-off") if args.arm == "all" else (args.arm,)
    for arm in arms:
        loop_n, exec_n, worker_n, n_fc, n_cs, sites, samples = run_arm(arm)
        key = arm.replace("-", "_")
        print(f"RESULT {key}_loop_calls={loop_n} count")
        print(f"RESULT {key}_executor_calls={exec_n} count")
        print(f"RESULT {key}_worker_calls={worker_n} count")
        print(f"RESULT {key}_fold_coupling_calls={n_fc} count")
        print(f"RESULT {key}_coupling_sample_calls={n_cs} count")
        print(f"RESULT {key}_coupling_samples_len={len(samples)} count")
        if sites:
            print(f"# sites[{arm}]: {sites}")

    d_proc = time.process_time() - t_proc0
    d_thr = time.thread_time() - t_thr0
    tf = (d_proc / d_thr) if d_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
