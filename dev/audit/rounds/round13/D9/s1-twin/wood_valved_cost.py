#!/usr/bin/env python3
"""Measure per-substep valved/two-tank Python loop cost and wood_share calls.

Metric definition:
  Process CPU (``time.process_time()``) and call counts of
  ``zone_physics._valved_flows``, ``valve_store.nzone_valve_delivery``,
  ``valve_store._stores_backing``, ``valve_store.wood_share``, and
  ``DhwPlanner._dhw_coil_wood_forecast`` relative to direct two-zone
  (``winter_two_zone_no_dhw``) and ``tests/stress.py:reference_solve``.

Command:
  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s1-twin/wood_valved_cost.py
Perturbation:
  --perturb null_direct        (runs winter_two_zone_no_dhw; expected to_zero: 0 _valved_flows/wood_share calls)
  --perturb horizon_6h         (runs wood_two_tank at hours=6 vs 24; expected down: fewer calls and CPU ms)
  --perturb wood_share_fast_r1 (checks exact parity & CPU delta of an all-r1 short-circuit in wood_share)

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  winter_two_zone_no_dhw (null): 0 _valved_flows, 0 wood_share calls
  wood_two_tank: ~87k _valved_flows/wood_share calls, ~22-25 s host (~110-125 s Pi at F=5, >B1)
  wood_coil: ~55k _valved_flows/wood_share calls, ~15-18 s host (~75-90 s Pi at F=5, >B1)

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
import contextlib
import json
import resource
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import golden
import stress
from heatpump_optimizer import dhw_planner, optimizer as opt_mod, valve_store, zone_physics
from heatpump_optimizer.thermal_model import ThermalModel


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except OSError:
        return 0


def _load1() -> float:
    return float(os.getloadavg()[0])


class _Counters:
    def __init__(self, track_wood_regions: bool = False) -> None:
        self.track_wood_regions = track_wood_regions
        self.reset()

    def reset(self) -> None:
        self.run_span_calls = 0
        self.direct_span_calls = 0
        self.valved_flows_calls = 0
        self.nzone_delivery_calls = 0
        self.stores_backing_calls = 0
        self.wood_share_calls = 0
        self.wood_share_all_r1 = 0
        self.wood_share_any_r2 = 0
        self.wood_share_any_r3 = 0
        self.wood_share_rows = 0
        self.coil_forecast_calls = 0
        self.coil_forecast_ms = 0.0
        self.batch_rows = 0
        self.scalar_steps = 0
        self.max_n_sub = 0


@contextlib.contextmanager
def _hook(cnt: _Counters, fast_r1: bool = False):
    orig_rs = zone_physics._run_span
    orig_ds = zone_physics._direct_span
    orig_vf = zone_physics._valved_flows
    orig_nd = zone_physics.nzone_valve_delivery
    orig_nd_vs = valve_store.nzone_valve_delivery
    orig_sb = valve_store._stores_backing
    orig_ws = valve_store.wood_share
    orig_ns = zone_physics.nzone_substeps
    orig_cf = dhw_planner.DhwPlanner._dhw_coil_wood_forecast
    orig_batch = ThermalModel.simulate_trajectory_batch
    orig_step = ThermalModel.simulate_step

    def w_ns(*args, **kwargs):
        n = orig_ns(*args, **kwargs)
        if n > cnt.max_n_sub:
            cnt.max_n_sub = int(n)
        return n

    def w_rs(*args, **kwargs):
        cnt.run_span_calls += 1
        return orig_rs(*args, **kwargs)

    def w_ds(*args, **kwargs):
        cnt.direct_span_calls += 1
        return orig_ds(*args, **kwargs)

    def w_vf(*args, **kwargs):
        cnt.valved_flows_calls += 1
        return orig_vf(*args, **kwargs)

    def w_nd(*args, **kwargs):
        cnt.nzone_delivery_calls += 1
        return orig_nd(*args, **kwargs)

    def w_sb(*args, **kwargs):
        cnt.stores_backing_calls += 1
        return orig_sb(*args, **kwargs)

    def w_ws(wood_temp, hp_temp, flow_set, floor_temp, margin=valve_store.WOOD_TANK_MIN_MARGIN):
        cnt.wood_share_calls += 1
        if cnt.track_wood_regions:
            r1 = wood_temp >= flow_set
            cnt.wood_share_rows += int(np.size(r1))
            if bool(np.all(r1)):
                cnt.wood_share_all_r1 += 1
            else:
                r2 = (~r1) & (hp_temp > flow_set)
                if bool(np.any(r2)):
                    cnt.wood_share_any_r2 += 1
                if bool(np.any((~r1) & (~r2))):
                    cnt.wood_share_any_r3 += 1
        if fast_r1:
            r1 = wood_temp >= flow_set
            if bool(np.all(r1)):
                shp = np.broadcast_shapes(np.shape(wood_temp), np.shape(hp_temp), np.shape(floor_temp))
                return np.ones(shp, dtype=np.float64)
        return orig_ws(wood_temp, hp_temp, flow_set, floor_temp, margin=margin)

    def w_cf(self_p, *args, **kwargs):
        cnt.coil_forecast_calls += 1
        t0 = time.process_time()
        try:
            return orig_cf(self_p, *args, **kwargs)
        finally:
            cnt.coil_forecast_ms += (time.process_time() - t0) * 1000.0

    def w_batch(self_m, *args, **kwargs):
        pm = kwargs.get("power_matrix") if "power_matrix" in kwargs else (args[1] if len(args) > 1 else None)
        if pm is not None:
            cnt.batch_rows += int(np.atleast_2d(pm).shape[0])
        return orig_batch(self_m, *args, **kwargs)

    def w_step(self_m, *args, **kwargs):
        cnt.scalar_steps += 1
        return orig_step(self_m, *args, **kwargs)

    zone_physics.nzone_substeps = w_ns
    zone_physics._run_span = w_rs
    zone_physics._direct_span = w_ds
    zone_physics._valved_flows = w_vf
    zone_physics.nzone_valve_delivery = w_nd
    valve_store.nzone_valve_delivery = w_nd
    valve_store._stores_backing = w_sb
    valve_store.wood_share = w_ws
    dhw_planner.DhwPlanner._dhw_coil_wood_forecast = w_cf
    ThermalModel.simulate_trajectory_batch = w_batch
    ThermalModel.simulate_step = w_step
    try:
        yield
    finally:
        zone_physics.nzone_substeps = orig_ns
        zone_physics._run_span = orig_rs
        zone_physics._direct_span = orig_ds
        zone_physics._valved_flows = orig_vf
        zone_physics.nzone_valve_delivery = orig_nd
        valve_store.nzone_valve_delivery = orig_nd_vs
        valve_store._stores_backing = orig_sb
        valve_store.wood_share = orig_ws
        dhw_planner.DhwPlanner._dhw_coil_wood_forecast = orig_cf
        ThermalModel.simulate_trajectory_batch = orig_batch
        ThermalModel.simulate_step = orig_step


def _run_case(label: str, kw: dict[str, Any], *, track_wood_regions: bool = False, fast_r1: bool = False) -> dict[str, Any]:
    case = golden.make(**kw)
    inputs = opt_mod.SolveInputs(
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
    cnt = _Counters(track_wood_regions=track_wood_regions)
    # 1. Pure unhooked timing for clean CPU measurement (no Python wrapper overhead per 87k calls)
    p0 = time.process_time()
    t0 = time.thread_time()
    res_clean = case["optimizer"].optimize(inputs=inputs)
    clean_proc_ms = (time.process_time() - p0) * 1000.0
    clean_thr_ms = (time.thread_time() - t0) * 1000.0

    # 2. Hooked pass for exact call counts (and optional fast_r1 parity check)
    case2 = golden.make(**kw)
    inputs2 = opt_mod.SolveInputs(
        state=case2["state"],
        start_time=golden.START,
        forecast=opt_mod.ForecastSeries(
            prices=case2["prices"],
            outdoor_temps=case2["outdoor"],
            wind_speeds=case2["wind"],
            precipitation=case2["rain"],
            solar_radiation=case2["solar"],
        ),
    )
    with _hook(cnt, fast_r1=fast_r1):
        p1 = time.process_time()
        res_hook = case2["optimizer"].optimize(inputs=inputs2)
        hook_proc_ms = (time.process_time() - p1) * 1000.0

    if res_hook.status != res_clean.status:
        raise RuntimeError(f"{label}: hooked status {res_hook.status!r} != clean {res_clean.status!r}")
    cost_match = bool(np.isclose(res_clean.predicted_cost, res_hook.predicted_cost, atol=0.0, rtol=0.0))
    if not fast_r1 and not cost_match:
        raise RuntimeError(f"{label}: hooked cost {res_hook.predicted_cost} != clean {res_clean.predicted_cost}")

    total_sse = cnt.batch_rows + cnt.scalar_steps
    return {
        "label": label,
        "n_steps": len(case["prices"]),
        "status": res_clean.status,
        "cost_clean": float(res_clean.predicted_cost),
        "cost_hook": float(res_hook.predicted_cost),
        "cost_match": cost_match,
        "n_sub": cnt.max_n_sub,
        "clean_proc_ms": clean_proc_ms,
        "clean_thr_ms": clean_thr_ms,
        "hook_proc_ms": hook_proc_ms,
        "pi_s": clean_proc_ms * 5.0 / 1000.0,
        "total_sse": total_sse,
        "batch_rows": cnt.batch_rows,
        "scalar_steps": cnt.scalar_steps,
        "cpu_ms_per_1k_sse": clean_proc_ms * 1000.0 / total_sse if total_sse else 0.0,
        "run_span_calls": cnt.run_span_calls,
        "direct_span_calls": cnt.direct_span_calls,
        "valved_flows_calls": cnt.valved_flows_calls,
        "nzone_delivery_calls": cnt.nzone_delivery_calls,
        "stores_backing_calls": cnt.stores_backing_calls,
        "wood_share_calls": cnt.wood_share_calls,
        "wood_share_all_r1": cnt.wood_share_all_r1,
        "wood_share_any_r2": cnt.wood_share_any_r2,
        "wood_share_any_r3": cnt.wood_share_any_r3,
        "wood_share_rows": cnt.wood_share_rows,
        "coil_forecast_calls": cnt.coil_forecast_calls,
        "coil_forecast_ms": cnt.coil_forecast_ms,
    }


def _micro_wood_share(n_calls: int = 50000, width: int = 97) -> dict[str, Any]:
    """Direct microbenchmark of valve_store.wood_share: all-r1 vs mixed vs fast_r1."""
    orig_ws = valve_store.wood_share
    hp_t = np.full(width, 40.0, dtype=np.float64)
    fl_t = np.full(width, 20.0, dtype=np.float64)
    wood_hot = np.full(width, 60.0, dtype=np.float64)
    wood_mix = np.linspace(25.0, 60.0, width, dtype=np.float64)
    flow_set = 42.0

    def fast_ws(wt, ht, fs, ft, margin=valve_store.WOOD_TANK_MIN_MARGIN):
        r1 = wt >= fs
        if bool(np.all(r1)):
            shp = np.broadcast_shapes(np.shape(wt), np.shape(ht), np.shape(ft))
            return np.ones(shp, dtype=np.float64)
        return orig_ws(wt, ht, fs, ft, margin=margin)

    parity_hot = bool(np.array_equal(orig_ws(wood_hot, hp_t, flow_set, fl_t), fast_ws(wood_hot, hp_t, flow_set, fl_t)))
    parity_mix = bool(np.array_equal(orig_ws(wood_mix, hp_t, flow_set, fl_t), fast_ws(wood_mix, hp_t, flow_set, fl_t)))

    t0 = time.process_time()
    for _ in range(n_calls):
        orig_ws(wood_hot, hp_t, flow_set, fl_t)
    orig_hot_ms = (time.process_time() - t0) * 1000.0

    t1 = time.process_time()
    for _ in range(n_calls):
        fast_ws(wood_hot, hp_t, flow_set, fl_t)
    fast_hot_ms = (time.process_time() - t1) * 1000.0

    t2 = time.process_time()
    for _ in range(n_calls):
        orig_ws(wood_mix, hp_t, flow_set, fl_t)
    orig_mix_ms = (time.process_time() - t2) * 1000.0

    t3 = time.process_time()
    for _ in range(n_calls):
        fast_ws(wood_mix, hp_t, flow_set, fl_t)
    fast_mix_ms = (time.process_time() - t3) * 1000.0

    return {
        "n_calls": n_calls,
        "width": width,
        "parity_hot": parity_hot,
        "parity_mix": parity_mix,
        "orig_hot_ms": orig_hot_ms,
        "fast_hot_ms": fast_hot_ms,
        "hot_speedup": orig_hot_ms / max(fast_hot_ms, 1e-6),
        "orig_mix_ms": orig_mix_ms,
        "fast_mix_ms": fast_mix_ms,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--perturb",
        choices=("none", "null_direct", "horizon_6h", "wood_share_fast_r1"),
        default="none",
    )
    ap.add_argument("--json-out")
    args = ap.parse_args()

    ref_wall, ref_proc, ref_thr = stress.reference_solve()
    print(f"RESULT ref_proc_ms={ref_proc:.3f} ms")

    if args.perturb == "null_direct":
        r = _run_case("null_direct", dict(golden.SCENARIOS["winter_two_zone_no_dhw"]))
        print(f"RESULT perturb=null_direct label")
        print(f"RESULT valved_flows_calls={r['valved_flows_calls']} count")
        print(f"RESULT wood_share_calls={r['wood_share_calls']} count")
        print(f"RESULT clean_proc_ms={r['clean_proc_ms']:.2f} ms")
        print(f"RESULT cpu_ms_per_1k_sse={r['cpu_ms_per_1k_sse']:.2f} ms")
        tf = r["clean_proc_ms"] / r["clean_thr_ms"] if r["clean_thr_ms"] > 0 else 1.0
        print(f"RESULT thread_factor={tf:.4f} ratio")
        print(f"RESULT load1={_load1():.3f} load")
        print(f"RESULT swapins={_swapins()} count")
        return

    if args.perturb == "horizon_6h":
        kw = dict(golden.SCENARIOS["wood_two_tank"])
        kw["hours"] = 6
        r = _run_case("wood_two_tank_6h", kw, track_wood_regions=True)
        print(f"RESULT perturb=horizon_6h label")
        print(f"RESULT n_steps={r['n_steps']} steps")
        print(f"RESULT valved_flows_calls={r['valved_flows_calls']} count")
        print(f"RESULT wood_share_calls={r['wood_share_calls']} count")
        print(f"RESULT clean_proc_ms={r['clean_proc_ms']:.2f} ms")
        print(f"RESULT pi_s={r['pi_s']:.3f} s")
        print(f"RESULT cpu_ms_per_1k_sse={r['cpu_ms_per_1k_sse']:.2f} ms")
        tf = r["clean_proc_ms"] / r["clean_thr_ms"] if r["clean_thr_ms"] > 0 else 1.0
        print(f"RESULT thread_factor={tf:.4f} ratio")
        print(f"RESULT load1={_load1():.3f} load")
        print(f"RESULT swapins={_swapins()} count")
        return

    if args.perturb == "wood_share_fast_r1":
        m = _micro_wood_share()
        print(f"RESULT perturb=wood_share_fast_r1 label")
        print(f"RESULT micro_parity_hot={int(m['parity_hot'])} bool")
        print(f"RESULT micro_parity_mix={int(m['parity_mix'])} bool")
        print(f"RESULT micro_orig_hot_ms={m['orig_hot_ms']:.2f} ms")
        print(f"RESULT micro_fast_hot_ms={m['fast_hot_ms']:.2f} ms")
        print(f"RESULT micro_hot_speedup={m['hot_speedup']:.2f} ratio")
        print(f"RESULT micro_orig_mix_ms={m['orig_mix_ms']:.2f} ms")
        print(f"RESULT micro_fast_mix_ms={m['fast_mix_ms']:.2f} ms")
        r = _run_case("wood_two_tank_fast_r1", dict(golden.SCENARIOS["wood_two_tank"]), fast_r1=True)
        print(f"RESULT solve_cost_match={int(r['cost_match'])} bool")
        print(f"RESULT solve_hook_proc_ms={r['hook_proc_ms']:.2f} ms")
        tf = r["clean_proc_ms"] / r["clean_thr_ms"] if r["clean_thr_ms"] > 0 else 1.0
        print(f"RESULT thread_factor={tf:.4f} ratio")
        print(f"RESULT load1={_load1():.3f} load")
        print(f"RESULT swapins={_swapins()} count")
        return

    specs = [
        ("winter_two_zone_no_dhw", dict(golden.SCENARIOS["winter_two_zone_no_dhw"]), False),
        ("valve_storage", dict(golden.SCENARIOS["valve_storage"]), False),
        ("valve_storage_small_tank", dict(golden.SCENARIOS["valve_storage_small_tank"]), False),
        ("wood_two_tank", dict(golden.SCENARIOS["wood_two_tank"]), True),
        ("wood_coil", dict(golden.SCENARIOS["wood_coil"]), True),
    ]
    rows = []
    tot_p = 0.0
    tot_t = 0.0
    for label, kw, track in specs:
        r = _run_case(label, kw, track_wood_regions=track)
        rows.append(r)
        tot_p += r["clean_proc_ms"]
        tot_t += r["clean_thr_ms"]
        print(
            f"{label:24s} n={r['n_steps']:2d} nsub={r['n_sub']:2d} clean={r['clean_proc_ms']:8.1f}ms pi={r['pi_s']:6.2f}s "
            f"ref_x={r['clean_proc_ms']/ref_proc:5.1f} sse={r['total_sse']:6d} ms/1k={r['cpu_ms_per_1k_sse']:6.2f} "
            f"rs={r['run_span_calls']:5d} ds={r['direct_span_calls']:5d} vf={r['valved_flows_calls']:7d} "
            f"ws={r['wood_share_calls']:7d} all_r1={r['wood_share_all_r1']:6d} r2={r['wood_share_any_r2']:6d} r3={r['wood_share_any_r3']:6d} "
            f"coil={r['coil_forecast_calls']:2d}({r['coil_forecast_ms']:.1f}ms)"
        )

    by = {r["label"]: r for r in rows}
    direct_rate = by["winter_two_zone_no_dhw"]["cpu_ms_per_1k_sse"]
    st_rate = by["valve_storage_small_tank"]["cpu_ms_per_1k_sse"]
    wt_rate = by["wood_two_tank"]["cpu_ms_per_1k_sse"]
    wc_rate = by["wood_coil"]["cpu_ms_per_1k_sse"]
    print(f"RESULT direct_valved_flows_calls={by['winter_two_zone_no_dhw']['valved_flows_calls']} count")
    print(f"RESULT direct_wood_share_calls={by['winter_two_zone_no_dhw']['wood_share_calls']} count")
    print(f"RESULT direct_ms_per_1k_sse={direct_rate:.2f} ms")
    print(f"RESULT valve_storage_n_sub={by['valve_storage']['n_sub']} count")
    print(f"RESULT valve_storage_proc_ms={by['valve_storage']['clean_proc_ms']:.2f} ms")
    print(f"RESULT valve_storage_pi_s={by['valve_storage']['pi_s']:.3f} s")
    print(f"RESULT valve_storage_valved_flows_calls={by['valve_storage']['valved_flows_calls']} count")
    print(f"RESULT valve_storage_ms_per_1k_sse={by['valve_storage']['cpu_ms_per_1k_sse']:.2f} ms")
    print(f"RESULT valve_storage_small_tank_n_sub={by['valve_storage_small_tank']['n_sub']} count")
    print(f"RESULT valve_storage_small_tank_proc_ms={by['valve_storage_small_tank']['clean_proc_ms']:.2f} ms")
    print(f"RESULT valve_storage_small_tank_pi_s={by['valve_storage_small_tank']['pi_s']:.3f} s")
    print(f"RESULT valve_storage_small_tank_ref_x={by['valve_storage_small_tank']['clean_proc_ms']/ref_proc:.1f} ratio")
    print(f"RESULT valve_storage_small_tank_valved_flows_calls={by['valve_storage_small_tank']['valved_flows_calls']} count")
    print(f"RESULT valve_storage_small_tank_ms_per_1k_sse={st_rate:.2f} ms")
    print(f"RESULT valve_storage_small_tank_vs_direct_rate={st_rate/max(direct_rate,1e-6):.2f} ratio")
    print(f"RESULT wood_two_tank_n_sub={by['wood_two_tank']['n_sub']} count")
    print(f"RESULT wood_two_tank_proc_ms={by['wood_two_tank']['clean_proc_ms']:.2f} ms")
    print(f"RESULT wood_two_tank_pi_s={by['wood_two_tank']['pi_s']:.3f} s")
    print(f"RESULT wood_two_tank_ref_x={by['wood_two_tank']['clean_proc_ms']/ref_proc:.1f} ratio")
    print(f"RESULT wood_two_tank_valved_flows_calls={by['wood_two_tank']['valved_flows_calls']} count")
    print(f"RESULT wood_two_tank_wood_share_calls={by['wood_two_tank']['wood_share_calls']} count")
    print(f"RESULT wood_two_tank_wood_share_all_r1={by['wood_two_tank']['wood_share_all_r1']} count")
    print(f"RESULT wood_two_tank_ms_per_1k_sse={wt_rate:.2f} ms")
    print(f"RESULT wood_two_tank_vs_direct_rate={wt_rate/max(direct_rate,1e-6):.2f} ratio")
    print(f"RESULT wood_coil_proc_ms={by['wood_coil']['clean_proc_ms']:.2f} ms")
    print(f"RESULT wood_coil_pi_s={by['wood_coil']['pi_s']:.3f} s")
    print(f"RESULT wood_coil_valved_flows_calls={by['wood_coil']['valved_flows_calls']} count")
    print(f"RESULT wood_coil_coil_forecast_calls={by['wood_coil']['coil_forecast_calls']} count")
    print(f"RESULT wood_coil_coil_forecast_ms={by['wood_coil']['coil_forecast_ms']:.2f} ms")
    print(f"RESULT wood_coil_ms_per_1k_sse={wc_rate:.2f} ms")
    print(f"RESULT wood_coil_vs_direct_rate={wc_rate/max(direct_rate,1e-6):.2f} ratio")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps({"ref_proc_ms": ref_proc, "rows": rows}, indent=2))

    tf = tot_p / tot_t if tot_t > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.3f} load")
    print(f"RESULT swapins={_swapins()} count")


if __name__ == "__main__":
    main()
