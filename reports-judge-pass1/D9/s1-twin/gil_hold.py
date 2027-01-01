#!/usr/bin/env python3
"""Measure longest contiguous GIL hold and starvation share on a real asyncio loop.

Metric definition:
  Maximum gap between 1 ms heartbeat ticks of a task on a real asyncio event
  loop while the solve runs in a ``ThreadPoolExecutor(max_workers=1)``;
  ``starvation_share`` = sum(gaps > 5 ms) / solve_wall_ms. Never on ``FakeHass``.

Command:
  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s1-twin/gil_hold.py
Perturbation:
  --arm no_yield       (patches optimizer._gil_yield to no-op; expected up: max_gap/starvation)
  --arm sleep_1ms      (patches optimizer._gil_yield to sleep(0.001); expected down: max_gap/starvation)
  --arm sleep_2ms      (patches optimizer._gil_yield to sleep(0.002); expected down: max_gap/starvation)
  --arm contyield_5ms  (time-gated sleep(0.001) every 5 ms inside _gil_yield and DHW/Store loops)
  --arm all            (runs baseline, no_yield, sleep_1ms, sleep_2ms, contyield_5ms)

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  baseline starvation_share > 0 on heavy solves (known open D9-s1-02)
  no_yield >= baseline; sleep_1ms/sleep_2ms sharply lower max_gap_ms (provisional: true, host/load sensitive)

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Intel Xeon @ 2.00GHz, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
"""
from __future__ import annotations

import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import concurrent.futures
import contextlib
import json
import resource
import sys
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np

sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import golden
import stress
from heatpump_optimizer import dhw_charges, dhw_planner, optimizer as opt_mod, whatif
from heatpump_optimizer.thermal_model import ThermalModel
from heatpump_optimizer.zone_groups import ZoneGroupSpec


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except OSError:
        return 0


def _load1() -> float:
    return float(os.getloadavg()[0])


def _make_inputs(case: dict[str, Any]) -> opt_mod.SolveInputs:
    return opt_mod.SolveInputs(
        state=case["state"],
        start_time=golden.START,
        forecast=opt_mod.ForecastSeries(
            prices=case["prices"],
            outdoor_temps=case["outdoor"],
            wind_speeds=case["wind"],
            precipitation=case["rain"],
            solar_radiation=case["solar"],
        ),
    )


def _build_cases() -> dict[str, tuple[Callable[[], Any], str]]:
    out: dict[str, tuple[Callable[[], Any], str]] = {}
    for name in (
        "winter_single_no_dhw",
        "winter_single_dhw",
        "winter_two_zone_no_dhw",
        "winter_two_zone_dhw",
        "horizon_48h",
        "valve_storage",
        "wood_two_tank",
        "wood_coil",
        "everything_on",
    ):
        def _mk(n=name):
            c = golden.make(**golden.SCENARIOS[n])
            inp = _make_inputs(c)
            return opt_mod.optimize_in_process(c["optimizer"], inp)
        out[name] = (_mk, "optimize_in_process")

    # 3-zone nzone_active + DHW
    def _mk_nzone():
        groups = tuple(
            ZoneGroupSpec(
                f"g{i}", f"Z{i}",
                ua_share=1/3, emitter_share=1/3, area_share=1/3, solar_share=1/3,
                thermal_mass_kwh_per_k=2.5,
                emitter_kind="slab" if i == 0 else "radiators",
                slab_mass_kwh_per_k=4.0 if i == 0 else 0.0,
                slab_transfer_kw_per_k=0.5 if i == 0 else 0.0,
                adjacency=((f"g{i+1}", 0.05),) if i < 2 else (),
            )
            for i in range(3)
        )
        c = golden.make(two_zone=False, dhw=True, param_overrides={"zone_groups": groups, "zone_loss_ratios": (1.0, 1.0, 1.0)})
        return opt_mod.optimize_in_process(c["optimizer"], _make_inputs(c))
    out["nzone_3_dhw"] = (_mk_nzone, "optimize_in_process")

    # Priced stops + cycling_cost + two-zone DHW (heaviest DHW + multi-arm)
    def _mk_ps_2z():
        c = golden.make(
            two_zone=True,
            dhw=True,
            opt_overrides={
                "cycling_cost": 0.5,
                "clamp_planned_levels": False,
                "duty_switch_stop_probability": (1.0, 0.0),
                "duty_switch_off_seconds": (501.0, 0.0),
            },
        )
        return opt_mod.optimize_in_process(c["optimizer"], _make_inputs(c))
    out["priced_stops_2z_dhw"] = (_mk_ps_2z, "optimize_in_process")

    # Non-_multi_start_minimize: DHW build with cycling_cost (LP + greedy + repair + _StoreProgram.plan)
    def _mk_dhw_build():
        from dataclasses import replace as _rep

        class _Got(Exception):
            pass

        c = golden.make(
            two_zone=False,
            dhw=True,
            opt_overrides={"cycling_cost": 0.5, "clamp_planned_levels": False},
        )
        opt = c["optimizer"]
        inp = _make_inputs(c)

        def _grab(_o, h, planner):
            raise _Got((h, planner))

        try:
            opt.optimize(inputs=_rep(inp, instead=_grab))
        except _Got as got:
            h, planner = got.args[0]
        return planner._build_dhw_requirements(h, p_max=opt.model.params.max_electrical_power)
    out["dhw_build_store_program"] = (_mk_dhw_build, "DhwPlanner._build_dhw_requirements")

    # Non-_multi_start_minimize: whatif.reference_days (called in async_simulate)
    def _mk_ref_days():
        c1 = golden.make(two_zone=True, dhw=True)
        c2 = golden.make(two_zone=True, dhw=True, opt_overrides={"target_temp": 20.0})
        return whatif.reference_days((c1["optimizer"], _make_inputs(c1)), (c2["optimizer"], _make_inputs(c2)))
    out["whatif_reference_days"] = (_mk_ref_days, "whatif.reference_days")

    # Two-zone 48h (longest single solve!)
    def _mk_2z_48h():
        c = golden.make(two_zone=True, dhw=True, hours=48)
        return opt_mod.optimize_in_process(c["optimizer"], _make_inputs(c))
    out["two_zone_dhw_48h"] = (_mk_2z_48h, "optimize_in_process")

    return out


@contextlib.contextmanager
def _patch_arm(arm: str):
    orig_yield = opt_mod._gil_yield
    orig_dhw_only = ThermalModel.simulate_dhw_only
    orig_store_plan = dhw_charges._StoreProgram.plan
    orig_sim_batch = ThermalModel.simulate_trajectory_batch
    last_yield = [time.monotonic()]
    yield_calls = [0]
    real_sleeps = [0]

    def _contyield():
        yield_calls[0] += 1
        now = time.monotonic()
        if now - last_yield[0] >= 0.005:
            last_yield[0] = now
            real_sleeps[0] += 1
            time.sleep(0.001)

    if arm == "baseline":
        def w_yield():
            yield_calls[0] += 1
            orig_yield()
        opt_mod._gil_yield = w_yield
    elif arm == "no_yield":
        def w_yield():
            yield_calls[0] += 1
        opt_mod._gil_yield = w_yield
    elif arm == "sleep_1ms":
        def w_yield():
            yield_calls[0] += 1
            real_sleeps[0] += 1
            time.sleep(0.001)
        opt_mod._gil_yield = w_yield
    elif arm == "sleep_2ms":
        def w_yield():
            yield_calls[0] += 1
            real_sleeps[0] += 1
            time.sleep(0.002)
        opt_mod._gil_yield = w_yield
    elif arm == "contyield_5ms":
        opt_mod._gil_yield = _contyield

        def w_dhw_only(self_m, *a, **k):
            _contyield()
            return orig_dhw_only(self_m, *a, **k)

        def w_store_plan(self_p, may_start):
            _contyield()
            return orig_store_plan(self_p, may_start)

        def w_sim_batch(self_m, *a, **k):
            _contyield()
            return orig_sim_batch(self_m, *a, **k)

        ThermalModel.simulate_dhw_only = w_dhw_only
        dhw_charges._StoreProgram.plan = w_store_plan
        ThermalModel.simulate_trajectory_batch = w_sim_batch
    else:
        raise ValueError(arm)

    try:
        yield yield_calls, real_sleeps
    finally:
        opt_mod._gil_yield = orig_yield
        ThermalModel.simulate_dhw_only = orig_dhw_only
        dhw_charges._StoreProgram.plan = orig_store_plan
        ThermalModel.simulate_trajectory_batch = orig_sim_batch


async def _measure_one(fn: Callable[[], Any], arm: str) -> dict[str, Any]:
    loop = asyncio.get_running_loop()
    gaps_ms: list[float] = []
    done = False
    exec_cpu_s = [0.0]

    def _run_job():
        t0 = time.thread_time()
        try:
            return fn()
        finally:
            exec_cpu_s[0] = time.thread_time() - t0

    async def _heartbeat():
        prev = time.perf_counter()
        while not done:
            await asyncio.sleep(0.001)
            now = time.perf_counter()
            gaps_ms.append((now - prev) * 1000.0)
            prev = now

    with _patch_arm(arm) as (yield_calls, real_sleeps):
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            # Warm up executor thread
            await loop.run_in_executor(pool, lambda: None)
            p0 = time.process_time()
            lt0 = time.thread_time()
            w0 = time.perf_counter()
            hb = asyncio.create_task(_heartbeat())
            await asyncio.sleep(0.005)
            gaps_ms.clear()
            try:
                await loop.run_in_executor(pool, _run_job)
            finally:
                done = True
                await hb
            wall_ms = (time.perf_counter() - w0) * 1000.0
            proc_ms = (time.process_time() - p0) * 1000.0
            loop_thr_ms = (time.thread_time() - lt0) * 1000.0
            exec_ms = exec_cpu_s[0] * 1000.0

    # Subtract deliberate second-thread CPU per README harness contract
    adj_proc_ms = max(0.0, proc_ms - exec_ms)
    tf = adj_proc_ms / loop_thr_ms if loop_thr_ms > 0.05 else 1.0
    max_gap = max(gaps_ms) if gaps_ms else 0.0
    p99_gap = float(np.percentile(gaps_ms, 99)) if gaps_ms else 0.0
    gt5 = [g for g in gaps_ms if g > 5.0]
    starv = sum(gt5) / wall_ms if wall_ms > 0 else 0.0
    return {
        "wall_ms": round(wall_ms, 2),
        "proc_ms": round(proc_ms, 2),
        "exec_cpu_ms": round(exec_ms, 2),
        "loop_cpu_ms": round(loop_thr_ms, 2),
        "thread_factor": round(tf, 4),
        "ticks": len(gaps_ms),
        "max_gap_ms": round(max_gap, 2),
        "p99_gap_ms": round(p99_gap, 2),
        "gaps_gt_5ms": len(gt5),
        "gaps_gt_20ms": sum(1 for g in gaps_ms if g > 20.0),
        "gaps_gt_100ms": sum(1 for g in gaps_ms if g > 100.0),
        "starvation_share": round(starv, 4),
        "yield_calls": yield_calls[0],
        "real_sleeps": real_sleeps[0],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--arm",
        choices=("baseline", "no_yield", "sleep_1ms", "sleep_2ms", "contyield_5ms", "all"),
        default="all",
    )
    ap.add_argument("--repeats", type=int, default=2)
    ap.add_argument("--only", help="Comma-separated scenario names")
    ap.add_argument("--json-out")
    args = ap.parse_args()

    ref_wall, ref_proc, ref_thr = stress.reference_solve()
    print(f"RESULT ref_proc_ms={ref_proc:.3f} ms")
    load_start = _load1()
    print(f"RESULT load1_start={load_start:.3f} load")

    cases = _build_cases()
    if args.only:
        wanted = set(args.only.split(","))
        cases = {k: v for k, v in cases.items() if k in wanted}
    arms = (
        ("baseline", "no_yield", "sleep_1ms", "sleep_2ms", "contyield_5ms")
        if args.arm == "all"
        else (args.arm,)
    )

    records = []
    for arm in arms:
        for name, (fn, sym) in cases.items():
            # Keep non-baseline arms focused on representative + worst cases unless --only specified
            if arm != "baseline" and not args.only and name not in (
                "winter_single_dhw",
                "winter_two_zone_dhw",
                "wood_coil",
                "dhw_build_store_program",
                "whatif_reference_days",
            ):
                continue
            runs = []
            for _ in range(args.repeats):
                runs.append(asyncio.run(_measure_one(fn, arm)))
            # Report worst (max_gap) and median
            best_med = sorted(runs, key=lambda r: r["max_gap_ms"])[len(runs) // 2]
            worst = max(runs, key=lambda r: r["max_gap_ms"])
            rec = {
                "arm": arm,
                "case": name,
                "symbol": sym,
                "median": best_med,
                "worst": worst,
                "runs": runs,
            }
            records.append(rec)
            print(
                f"{arm:14s} {name:24s} wall={best_med['wall_ms']:7.1f}ms "
                f"max_gap={best_med['max_gap_ms']:6.2f}ms (worst={worst['max_gap_ms']:6.2f}) "
                f"p99={best_med['p99_gap_ms']:5.2f}ms starv={best_med['starvation_share']:.3f} "
                f">5={best_med['gaps_gt_5ms']:3d} >100={best_med['gaps_gt_100ms']} "
                f"yc={best_med['yield_calls']:4d} sl={best_med['real_sleeps']:3d} "
                f"exec={best_med['exec_cpu_ms']:6.1f}ms tf={best_med['thread_factor']:.3f}"
            )

    base_recs = [r for r in records if r["arm"] == "baseline"]
    if base_recs:
        wmax = max(r["worst"]["max_gap_ms"] for r in base_recs)
        wstarv = max(r["worst"]["starvation_share"] for r in base_recs)
        print(f"RESULT baseline_worst_max_gap_ms={wmax:.2f} ms")
        print(f"RESULT baseline_worst_starvation_share={wstarv:.4f} ratio")
        print(f"RESULT baseline_over_b2_100ms_count={sum(1 for r in base_recs if r['worst']['max_gap_ms'] > 100.0)} count")
        for r in base_recs:
            print(f"RESULT base_{r['case']}_max_gap_ms={r['worst']['max_gap_ms']:.2f} ms")
            print(f"RESULT base_{r['case']}_starvation={r['worst']['starvation_share']:.4f} ratio")

    for arm in arms:
        ar = [r for r in records if r["arm"] == arm]
        if ar:
            print(f"RESULT {arm}_worst_max_gap_ms={max(r['worst']['max_gap_ms'] for r in ar):.2f} ms")
            print(f"RESULT {arm}_mean_starvation={float(np.mean([r['median']['starvation_share'] for r in ar])):.4f} ratio")

    # Adjusted thread factor (process minus deliberate executor thread CPU)
    tot_adj_proc = sum(max(0.0, run["proc_ms"] - run["exec_cpu_ms"]) for rec in records for run in rec["runs"])
    tot_loop_cpu = sum(run["loop_cpu_ms"] for rec in records for run in rec["runs"])
    tot_exec_cpu = sum(run["exec_cpu_ms"] for rec in records for run in rec["runs"])
    print(f"RESULT subtracted_exec_cpu_ms={tot_exec_cpu:.2f} ms")
    print(f"RESULT loop_cpu_ms={tot_loop_cpu:.2f} ms")
    print(f"RESULT thread_factor={tot_adj_proc / tot_loop_cpu if tot_loop_cpu > 0 else 1.0:.4f} ratio")
    print(f"RESULT load1={_load1():.3f} load")
    print(f"RESULT swapins={_swapins()} count")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps({"ref_proc_ms": ref_proc, "load1_start": load_start, "records": records}, indent=2))


if __name__ == "__main__":
    main()
